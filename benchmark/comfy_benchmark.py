#!/usr/bin/env python3
"""
ComfyUI resolution/upscale benchmark harness.

Drives ComfyUI over its HTTP API + WebSocket, runs each workflow N times,
and records:
  * every node's settings (KSampler, latent image, VAE decode/tiled-VAE,
    upscale model, etc.) -> settings.csv + settings_<condition>.json
  * per-node execution time for every run            -> timings_long.csv
  * per-run totals + per-stage sums + peak VRAM       -> timings_runs.csv

Cold vs warm: each condition is first run "cold" (models unloaded via /free,
so loader-node times = real load cost), then "warm" (loaders cached, so you
measure pure sampling + decode + upscale).

Zero third-party dependencies. Run with any Python 3.8+.

Typical use:
  1. In ComfyUI: Settings -> enable "Dev mode" -> on each of your 4 workflows
     click "Save (API Format)". Drop the 4 .json files in ./workflows/
     (e.g. native256.json, up256.json, native512.json, up512.json).
  2. Start ComfyUI.
  3. python3 comfy_benchmark.py
"""

import copy
import csv
import json
import math
import os
import socket
import struct
import subprocess
import sys
import threading
import time
import urllib.request
import uuid
from base64 import b64encode
from datetime import datetime
from glob import glob

# ----------------------------------------------------------------------------
# CONFIG
# ----------------------------------------------------------------------------
SERVER       = "127.0.0.1:8188"   # ComfyUI host:port
WORKFLOW_DIR = "workflows"        # folder of *.json (API-format) workflows
RESULT_DIR   = "results"

# Results accumulate across invocations. Each run is tagged with a "session" so
# you can benchmark native256 today and up512 next week into the SAME report,
# and so repeated runs (e.g. with changed prompts) are kept separate, not merged.
APPEND_RESULTS = True   # True: append to existing CSVs. False: overwrite them.
SESSION_LABEL  = None   # None -> timestamp. Or set/pass a label, e.g. "elf-prompt".

COLD_RUNS          = 1     # runs after unloading models (captures load time)
WARM_RUNS          = 10    # runs with models cached (captures gen/upscale time)
DISCARD_FIRST_WARM = True  # drop 1st warm run (CUDA autotune / allocator warmup)
FREE_BEFORE_COLD   = True  # POST /free before each cold run
RESEED_EACH_RUN    = False # if True, randomize seed each run; else keep workflow's
RUN_TIMEOUT_S      = 600   # abort a run if it exceeds this

# "True use" sweep. People rarely generate 1:1, so each workflow is also run in
# landscape and portrait, and at batch 1 & 4 (per the plan's Speed axis). The
# harness overrides the EmptyLatentImage node to the dimensions below.
#
# We don't invent our own aspect dimensions -- we follow what the popular tools
# actually expose, so the numbers reflect what users really generate. CivitAI's
# on-site generator (civitai.com and the civitai.red mirror share one generator)
# offers exactly Square / Landscape / Portrait, with 3:2 / 2:3 as the non-square
# presets; SDXL/Flux finetunes use the 1024 training buckets. That gives:
#   256-class : 256x256 . 384x256 . 256x384    (3:2, extrapolated -- no native 256 model)
#   512-class : 512x512 . 768x512 . 512x768    (SD1.5 / CivitAI preset, exact 3:2)
#   1024-class: 1024x1024 . 1216x832 . 832x1216 (SDXL / Flux / CivitAI bucket, ~3:2)
# Each aspect maps the workflow's own square size (the rung) to those dims; an
# off-table size falls back to a 3:2 constant-area shape rounded to /64.
SWEEP_LATENT = True
ASPECT_PRESETS = {       # aspect -> {square_side: (width, height)}
    "square":    {256: (256, 256),  512: (512, 512),  1024: (1024, 1024)},
    "landscape": {256: (384, 256),  512: (768, 512),  1024: (1216, 832)},
    "portrait":  {256: (256, 384),  512: (512, 768),  1024: (832, 1216)},
}
BATCH_SIZES = [1, 4]
# Total generations ≈ conditions × aspects × batches × (COLD_RUNS + WARM_RUNS).
# Trim ASPECTS / BATCH_SIZES / WARM_RUNS if that is too much wall-clock.
VRAM_POLL          = True  # poll nvidia-smi for peak VRAM per run (optional)
VRAM_GPU_INDEX     = 0

# Map a node's class_type -> coarse stage, for the per-stage summary columns.
# Anything unmatched falls into "other". Adjust to your node set if needed.
STAGE_MAP = {
    "CheckpointLoaderSimple": "load_model",
    "CheckpointLoader":       "load_model",
    "UNETLoader":             "load_model",
    "VAELoader":              "load_model",
    "CLIPLoader":             "load_model",
    "DualCLIPLoader":         "load_model",
    "LoraLoader":             "load_model",
    "UpscaleModelLoader":     "load_upscale_model",
    "CLIPTextEncode":         "conditioning",
    "EmptyLatentImage":       "latent",
    "EmptySD3LatentImage":    "latent",
    "KSampler":               "sampling",
    "KSamplerAdvanced":       "sampling",
    "SamplerCustom":          "sampling",
    "VAEDecode":              "vae_decode",
    "VAEDecodeTiled":         "vae_decode",
    "VAEEncode":              "vae_encode",
    "VAEEncodeTiled":         "vae_encode",
    "ImageUpscaleWithModel":  "upscale",
    "ImageScale":             "upscale",
    "ImageScaleBy":           "upscale",
    "LatentUpscale":          "upscale",
    "LatentUpscaleBy":        "upscale",
    "SaveImage":              "save",
    "PreviewImage":           "save",
}


# ----------------------------------------------------------------------------
# Minimal stdlib WebSocket client (RFC 6455, client side, text frames)
# ----------------------------------------------------------------------------
class WS:
    def __init__(self, host, port, path, timeout):
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(timeout)
        self.buf = b""
        key = b64encode(uuid.uuid4().bytes).decode()
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode())
        # read handshake response headers
        while b"\r\n\r\n" not in self.buf:
            self.buf += self.sock.recv(4096)
        head, self.buf = self.buf.split(b"\r\n\r\n", 1)
        if b"101" not in head.split(b"\r\n", 1)[0]:
            raise RuntimeError("WebSocket upgrade failed: " + head.decode(errors="replace"))

    def _read(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ConnectionError("socket closed")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def _send_frame(self, opcode, payload=b""):
        b1 = 0x80 | opcode
        mask = os.urandom(4)
        ln = len(payload)
        header = bytes([b1])
        if ln < 126:
            header += bytes([0x80 | ln])
        elif ln < 65536:
            header += bytes([0x80 | 126]) + struct.pack(">H", ln)
        else:
            header += bytes([0x80 | 127]) + struct.pack(">Q", ln)
        masked = bytes(p ^ mask[i % 4] for i, p in enumerate(payload))
        self.sock.sendall(header + mask + masked)

    def recv_text(self):
        """Return the next text message as str, transparently handling
        ping/pong and skipping binary (preview-image) frames."""
        data = b""
        while True:
            b0 = self._read(1)[0]
            fin = b0 & 0x80
            opcode = b0 & 0x0F
            b1 = self._read(1)[0]
            masked = b1 & 0x80
            ln = b1 & 0x7F
            if ln == 126:
                ln = struct.unpack(">H", self._read(2))[0]
            elif ln == 127:
                ln = struct.unpack(">Q", self._read(8))[0]
            mkey = self._read(4) if masked else b""
            payload = self._read(ln) if ln else b""
            if masked:
                payload = bytes(p ^ mkey[i % 4] for i, p in enumerate(payload))

            if opcode == 0x8:                     # close
                raise ConnectionError("server closed ws")
            if opcode == 0x9:                     # ping -> pong
                self._send_frame(0xA, payload)
                continue
            if opcode == 0xA:                     # pong
                continue
            if opcode == 0x2:                     # binary (preview) -> ignore
                continue
            data += payload                       # text / continuation
            if fin:
                return data.decode("utf-8", "replace")

    def close(self):
        try:
            self._send_frame(0x8)
            self.sock.close()
        except Exception:
            pass


# ----------------------------------------------------------------------------
# HTTP helpers
# ----------------------------------------------------------------------------
def http_post(path, obj):
    req = urllib.request.Request(
        f"http://{SERVER}{path}",
        data=json.dumps(obj).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read()
        return json.loads(body) if body else {}


def free_models():
    try:
        http_post("/free", {"unload_models": True, "free_memory": True})
    except Exception as e:
        print(f"  [warn] /free failed: {e}")


# ----------------------------------------------------------------------------
# VRAM poller (optional, via nvidia-smi)
# ----------------------------------------------------------------------------
class VramPeak:
    def __init__(self, gpu):
        self.gpu = gpu
        self.peak = 0
        self._stop = threading.Event()
        self._t = None
        self.ok = VRAM_POLL and self._probe() is not None

    def _probe(self):
        try:
            out = subprocess.check_output(
                ["nvidia-smi", f"--id={self.gpu}",
                 "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                stderr=subprocess.DEVNULL, timeout=5)
            return int(out.decode().strip().splitlines()[0])
        except Exception:
            return None

    def _loop(self):
        while not self._stop.is_set():
            v = self._probe()
            if v is not None:
                self.peak = max(self.peak, v)
            self._stop.wait(0.05)

    def __enter__(self):
        self.peak = 0
        self._stop.clear()
        if self.ok:
            self._t = threading.Thread(target=self._loop, daemon=True)
            self._t.start()
        return self

    def __exit__(self, *a):
        self._stop.set()
        if self._t:
            self._t.join(timeout=1)


# ----------------------------------------------------------------------------
# Workflow helpers
# ----------------------------------------------------------------------------
def load_workflows():
    files = sorted(glob(os.path.join(WORKFLOW_DIR, "*.json")))
    if not files:
        raise SystemExit(
            f"No workflows in ./{WORKFLOW_DIR}/. Export each from ComfyUI via "
            "'Save (API Format)' (Dev mode) and drop the .json files there.")
    conds = {}
    for f in files:
        with open(f) as fh:
            wf = json.load(fh)
        # Reject UI-format workflows (they have a top-level "nodes" list).
        if "nodes" in wf and "last_node_id" in wf:
            raise SystemExit(
                f"{f} looks like a UI export. Re-save it with 'Save (API Format)'.")
        conds[os.path.splitext(os.path.basename(f))[0]] = wf
    return conds


def node_label(wf, nid):
    n = wf.get(nid, {})
    title = (n.get("_meta") or {}).get("title")
    return n.get("class_type", "?"), (title or n.get("class_type", "?"))


_LATENT_TYPES = ("EmptyLatentImage", "EmptySD3LatentImage")


def _round64(x):
    return max(64, int(round(x / 64.0)) * 64)


def latent_dims(wf):
    """Return (width, height, batch) from the first latent node, or (None,)*3."""
    for n in wf.values():
        if n.get("class_type") in _LATENT_TYPES:
            ins = n.get("inputs", {})
            return ins.get("width"), ins.get("height"), ins.get("batch_size", 1)
    return None, None, None


def _aspect_dims(side, aspect):
    """Platform-standard (w, h) for a rung of the given square side, or a 3:2
    constant-area fallback (rounded to /64) when the side isn't in the table."""
    table = ASPECT_PRESETS.get(aspect, {})
    if side in table:
        return table[side]
    if aspect == "square":
        return side, side
    aw, ah = (3, 2) if aspect == "landscape" else (2, 3)
    return _round64(side * math.sqrt(aw / ah)), _round64(side * math.sqrt(ah / aw))


def apply_latent(wf, aspect, batch):
    """Override every latent node to the platform-standard dims for this aspect
    and the workflow's rung, plus batch. Returns (w, h)."""
    dims = (None, None)
    for n in wf.values():
        if n.get("class_type") in _LATENT_TYPES:
            ins = n.setdefault("inputs", {})
            try:
                side = round(math.sqrt(float(ins.get("width", 512))
                                       * float(ins.get("height", 512))))
            except (TypeError, ValueError):
                side = 512
            # snap to the nearest standard rung (256/512/1024) for table lookup
            near = min(ASPECT_PRESETS["square"], key=lambda k: abs(k - side))
            base = near if abs(near - side) <= 16 else side
            w, h = _aspect_dims(base, aspect)
            ins["width"], ins["height"], ins["batch_size"] = w, h, batch
            dims = (w, h)
    return dims


def maybe_reseed(wf, run_idx):
    if not RESEED_EACH_RUN:
        return
    for nid, n in wf.items():
        ins = n.get("inputs", {})
        for k in ("seed", "noise_seed"):
            if k in ins and isinstance(ins[k], int):
                ins[k] = (ins[k] + run_idx * 1000003) % (2**32)


def open_csv(path, fields):
    """Open a CSV for writing, appending (with header only when new) unless
    APPEND_RESULTS is False, in which case it truncates."""
    mode = "a" if APPEND_RESULTS else "w"
    new = (mode == "w") or (not os.path.exists(path)) or os.path.getsize(path) == 0
    fh = open(path, mode, newline="")
    w = csv.DictWriter(fh, fieldnames=fields)
    if new:
        w.writeheader()
    return fh, w


def dump_settings(conditions, session):
    """Append this session's settings to settings.csv (tagged with session) and
    save a verbatim per-session JSON copy of each workflow."""
    fields = ["session", "condition", "node_id", "class_type", "title", "input", "value"]
    fh, w = open_csv(os.path.join(RESULT_DIR, "settings.csv"), fields)
    for cond, wf in conditions.items():
        with open(os.path.join(RESULT_DIR, f"settings_{cond}__{session}.json"), "w") as jf:
            json.dump(wf, jf, indent=2)
        for nid, n in sorted(wf.items(), key=lambda kv: int(kv[0]) if kv[0].isdigit() else kv[0]):
            cls, title = node_label(wf, nid)
            for k, v in (n.get("inputs") or {}).items():
                # links look like [src_node_id, slot]; record as a reference
                if isinstance(v, list) and len(v) == 2 and isinstance(v[1], int):
                    val = f"<- node {v[0]}.{v[1]}"
                else:
                    val = json.dumps(v) if isinstance(v, (dict, list)) else v
                w.writerow({
                    "session": session, "condition": cond, "node_id": nid,
                    "class_type": cls, "title": title, "input": k, "value": val,
                })
    fh.close()
    print(f"  settings -> {RESULT_DIR}/settings.csv (session '{session}')")


# ----------------------------------------------------------------------------
# One run: queue prompt, collect per-node timings off the websocket
# ----------------------------------------------------------------------------
def run_once(ws, client_id, wf):
    """Returns (per_node {nid: {dur, cached, cls, title}}, total_s)."""
    resp = http_post("/prompt", {"prompt": wf, "client_id": client_id})
    pid = resp.get("prompt_id")
    if not pid:
        raise RuntimeError(f"queue failed: {resp}")

    per = {}
    cur_node = None
    cur_start = None
    t_start = None
    deadline = time.perf_counter() + RUN_TIMEOUT_S

    def close(nid, end):
        if nid is None:
            return
        cls, title = node_label(wf, nid)
        per.setdefault(nid, {"dur": 0.0, "cached": False, "cls": cls, "title": title})
        per[nid]["dur"] = end - cur_start

    while True:
        if time.perf_counter() > deadline:
            raise TimeoutError("run exceeded RUN_TIMEOUT_S")
        msg = json.loads(ws.recv_text())
        if msg.get("type") not in (
            "execution_start", "executing", "execution_cached",
            "execution_success", "execution_error",
        ):
            continue
        d = msg.get("data", {})
        if d.get("prompt_id") not in (pid, None):
            continue
        now = time.perf_counter()
        t = msg["type"]

        if t == "execution_start":
            t_start = now
        elif t == "execution_cached":
            for nid in d.get("nodes", []):
                cls, title = node_label(wf, nid)
                per[nid] = {"dur": 0.0, "cached": True, "cls": cls, "title": title}
        elif t == "executing":
            nid = d.get("node")
            if cur_node is not None:
                close(cur_node, now)
            if nid is None:
                break                      # execution finished
            cur_node, cur_start = nid, now
        elif t == "execution_success":
            if cur_node is not None:
                close(cur_node, now)
            break
        elif t == "execution_error":
            raise RuntimeError(f"node error: {d}")

    total = (now - t_start) if t_start else sum(v["dur"] for v in per.values())
    return per, total


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    os.makedirs(RESULT_DIR, exist_ok=True)
    # Session label: CLI arg > SESSION_LABEL config > timestamp.
    session = (sys.argv[1] if len(sys.argv) > 1 else None) or SESSION_LABEL \
        or datetime.now().strftime("%Y-%m-%d_%H%M%S")
    conditions = load_workflows()
    print(f"Session : {session}  ({'append' if APPEND_RESULTS else 'overwrite'})")
    print(f"Conditions: {', '.join(conditions)}")
    dump_settings(conditions, session)

    host, port = SERVER.split(":")
    port = int(port)
    client_id = uuid.uuid4().hex
    ws = WS(host, port, f"/ws?clientId={client_id}", timeout=RUN_TIMEOUT_S + 5)

    long_path = os.path.join(RESULT_DIR, "timings_long.csv")
    runs_path = os.path.join(RESULT_DIR, "timings_runs.csv")
    stages = sorted(set(STAGE_MAP.values()) | {"other"})

    long_fh, long_w = open_csv(long_path, [
        "session", "condition", "aspect", "batch", "run_type", "run", "node_id",
        "class_type", "title", "stage", "duration_s", "cached"])
    runs_fh, runs_w = open_csv(runs_path, [
        "session", "condition", "aspect", "batch", "width", "height", "run_type",
        "run", "total_s", "ms_per_image", "peak_vram_mb"] + stages)

    vram = VramPeak(VRAM_GPU_INDEX)
    if VRAM_POLL and not vram.ok:
        print("  [info] nvidia-smi unavailable -> peak_vram_mb left blank")

    def do_run(cond, wf, variant, run_type, run_idx, record):
        aspect, batch, width, height = variant
        maybe_reseed(wf, run_idx)
        with vram:
            per, total = run_once(ws, client_id, wf)
        if not record:
            return
        stage_sum = {s: 0.0 for s in stages}
        for nid, info in per.items():
            stg = STAGE_MAP.get(info["cls"], "other")
            stage_sum[stg] += info["dur"]
            long_w.writerow({
                "session": session, "condition": cond, "aspect": aspect,
                "batch": batch, "run_type": run_type, "run": run_idx,
                "node_id": nid, "class_type": info["cls"], "title": info["title"],
                "stage": stg, "duration_s": round(info["dur"], 4),
                "cached": info["cached"],
            })
        row = {"session": session, "condition": cond, "aspect": aspect,
               "batch": batch, "width": width, "height": height,
               "run_type": run_type, "run": run_idx, "total_s": round(total, 4),
               "ms_per_image": round(total * 1000.0 / (batch or 1), 1),
               "peak_vram_mb": vram.peak if vram.ok else ""}
        row.update({s: round(stage_sum[s], 4) for s in stages})
        runs_w.writerow(row)
        long_fh.flush(); runs_fh.flush()
        print(f"    {run_type} run {run_idx}: total={total:6.2f}s  "
              f"({total*1000.0/(batch or 1):6.0f} ms/img)  "
              f"sampling={stage_sum.get('sampling',0):5.2f}  "
              f"upscale={stage_sum.get('upscale',0):5.2f}  "
              f"load={stage_sum.get('load_model',0)+stage_sum.get('load_upscale_model',0):5.2f}"
              + (f"  vram={vram.peak}MB" if vram.ok else ""))

    # Build the variant list (aspect × batch), or a single pass-through variant.
    if SWEEP_LATENT:
        variant_specs = [(an, b) for an in ASPECT_PRESETS for b in BATCH_SIZES]
    else:
        variant_specs = [(None, None)]
    n_variants = len(conditions) * len(variant_specs)
    n_gens = n_variants * (COLD_RUNS + WARM_RUNS)
    print(f"Variants : {n_variants}  (~{n_gens} generations incl. warm-ups)")

    try:
        for cond, wf0 in conditions.items():
            for aname, batch in variant_specs:
                wf = copy.deepcopy(wf0)
                if SWEEP_LATENT:
                    w, h = apply_latent(wf, aname, batch)
                else:
                    w, h, batch = latent_dims(wf)
                    aname = "asis"
                variant = (aname, batch, w, h)
                print(f"\n=== {cond} · {aname} · b{batch} · {w}x{h} ===")
                for i in range(COLD_RUNS):
                    if FREE_BEFORE_COLD:
                        free_models()
                        time.sleep(1.0)
                    do_run(cond, wf, variant, "cold", i, record=True)
                for i in range(WARM_RUNS):
                    record = not (DISCARD_FIRST_WARM and i == 0)
                    do_run(cond, wf, variant, "warm", i, record=record)
                    if not record:
                        print("    warm run 0: (discarded warmup)")
    finally:
        ws.close()
        long_fh.close()
        runs_fh.close()

    print(f"\nDone.\n  per-node : {long_path}\n  per-run  : {runs_path}")
    try:
        import report
        rp = report.build(RESULT_DIR)
        print(f"  report   : {rp}  (open in a browser)")
    except Exception as e:
        print(f"  [warn] report generation failed: {e} "
              f"(run `python3 report.py {RESULT_DIR}` manually)")


if __name__ == "__main__":
    main()
