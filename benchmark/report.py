#!/usr/bin/env python3
"""
Render the benchmark CSVs into a single, readable, self-contained HTML report.

Results accumulate across runs, tagged by "session". Each workflow is swept over
aspect ratio (square / landscape / portrait) and batch size, so the report is a
matrix of condition × session × aspect × batch. Re-runs and prompt changes are
kept separate, never silently averaged. Individual warm runs are listed.

Reads results/: timings_runs.csv, settings.csv
Writes:        results/report.html  (no external assets)

Run standalone:  python3 report.py [results_dir]
Also invoked automatically at the end of comfy_benchmark.py.
"""

import csv
import html
import math
import os
import sys

# Stage -> (label, color). Order defines bar stacking + legend order.
STAGES = [
    ("load_model",         "Model load",   "#8b5cf6"),
    ("load_upscale_model", "Upscale load", "#a78bfa"),
    ("conditioning",       "Conditioning", "#64748b"),
    ("latent",             "Latent",       "#94a3b8"),
    ("sampling",           "Sampling",     "#3b82f6"),
    ("vae_decode",         "VAE decode",   "#10b981"),
    ("vae_encode",         "VAE encode",   "#059669"),
    ("upscale",            "Upscale",      "#f59e0b"),
    ("save",               "Save",         "#cbd5e1"),
    ("other",              "Other",        "#e2e8f0"),
]

# Settings surfaced as headline chips: (class_type, input) -> label.
# (Latent W/H/batch are NOT here — they vary per aspect/batch variant and are
#  shown per-variant instead.) Includes upscaler model AND upscale method.
HIGHLIGHT = [
    ("CheckpointLoaderSimple", "ckpt_name",      "Checkpoint"),
    ("CheckpointLoader",       "ckpt_name",      "Checkpoint"),
    ("UNETLoader",             "unet_name",      "UNET"),
    ("VAELoader",              "vae_name",       "VAE"),
    ("LoraLoader",             "lora_name",      "LoRA"),
    ("KSampler",               "steps",          "Steps"),
    ("KSampler",               "cfg",            "CFG"),
    ("KSampler",               "sampler_name",   "Sampler"),
    ("KSampler",               "scheduler",      "Scheduler"),
    ("KSampler",               "seed",           "Seed"),
    ("KSampler",               "denoise",        "Denoise"),
    ("KSamplerAdvanced",       "steps",          "Steps"),
    ("KSamplerAdvanced",       "cfg",            "CFG"),
    ("KSamplerAdvanced",       "sampler_name",   "Sampler"),
    ("KSamplerAdvanced",       "scheduler",      "Scheduler"),
    ("UpscaleModelLoader",     "model_name",     "Upscale model"),
    ("ImageUpscaleWithModel",  "upscale_method", "Upscale method"),
    ("ImageScale",             "upscale_method", "Resize method"),
    ("ImageScaleBy",           "upscale_method", "Resize method"),
    ("ImageScaleBy",           "scale_by",       "Scale ×"),
    ("LatentUpscale",          "upscale_method", "Latent method"),
    ("VAEDecodeTiled",         "tile_size",      "VAE tile"),
]


def _read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def _stats(values):
    vals = [v for v in values if v is not None]
    if not vals:
        return None, None
    m = sum(vals) / len(vals)
    if len(vals) < 2:
        return m, 0.0
    var = sum((v - m) ** 2 for v in vals) / (len(vals) - 1)
    return m, math.sqrt(var)


def _fmt(m, s, dec=2):
    if m is None:
        return "—"
    return (f"{m:.{dec}f} <span class='pm'>± {s:.{dec}f}</span>"
            if s else f"{m:.{dec}f}")


def _sess(row):
    return row.get("session") or "default"


def _variant(row):
    return (row["condition"], _sess(row),
            row.get("aspect") or "—", row.get("batch") or "1")


def aggregate(runs):
    """Group by (condition, session, aspect, batch)."""
    if not runs:
        return {}, []
    skip = {"session", "condition", "aspect", "batch", "width", "height",
            "run_type", "run", "total_s", "ms_per_image", "peak_vram_mb"}
    stage_cols = [c for c in runs[0].keys() if c not in skip]
    buckets, order = {}, []
    for r in runs:
        key = _variant(r)
        if key not in buckets:
            buckets[key] = {"warm": [], "cold": [], "first": r}
            order.append(key)
        buckets[key][r.get("run_type", "warm")].append(r)

    groups = {}
    for key in order:
        warm, cold = buckets[key]["warm"], buckets[key]["cold"]
        f = buckets[key]["first"]
        rec = {"stages": {}, "warm_rows": warm,
               "width": f.get("width"), "height": f.get("height")}
        for col in stage_cols:
            rec["stages"][col] = _stats([_f(r.get(col)) for r in warm])
        rec["total"] = _stats([_f(r.get("total_s")) for r in warm])
        rec["msimg"] = _stats([_f(r.get("ms_per_image")) for r in warm])
        rec["vram"] = _stats([_f(r.get("peak_vram_mb")) for r in warm if r.get("peak_vram_mb")])
        load = [(_f(r.get("load_model")) or 0) + (_f(r.get("load_upscale_model")) or 0)
                for r in cold]
        rec["cold_load"] = _stats(load)
        rec["n_warm"], rec["n_cold"] = len(warm), len(cold)
        groups[key] = rec
    return groups, order


def settings_by_cs(settings):
    """Group settings by (condition, session)."""
    out = {}
    for r in settings:
        out.setdefault((r["condition"], _sess(r)), []).append(r)
    return out


def chips_for(rows):
    chips = []
    for row in rows:                                   # prompts first
        if row["class_type"] == "CLIPTextEncode" and row["input"] == "text":
            v = str(row["value"])
            chips.append((row["title"] or "Prompt", v[:67] + "…" if len(v) > 70 else v))
    for cls, inp, label in HIGHLIGHT:
        for row in rows:
            if row["class_type"] == cls and row["input"] == inp:
                chips.append((label, str(row["value"])))
                break
    return chips


# ----------------------------------------------------------------------------
# HTML
# ----------------------------------------------------------------------------
CSS = """
:root{--bg:#0f172a;--card:#1e293b;--mut:#94a3b8;--fg:#e2e8f0;--line:#334155;--accent:#38bdf8}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);
  font:14px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
.wrap{max-width:1240px;margin:0 auto;padding:32px 24px 80px}
h1{font-size:24px;margin:0 0 4px}
h2{font-size:17px;margin:36px 0 12px;border-bottom:1px solid var(--line);padding-bottom:6px}
.sub{color:var(--mut);margin:0 0 8px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin:14px 0}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td{text-align:right;padding:6px 9px;border-bottom:1px solid var(--line)}
th:first-child,td:first-child{text-align:left}
th{color:var(--mut);font-weight:600;font-size:11px;text-transform:uppercase;letter-spacing:.03em}
tr:last-child td{border-bottom:none}
.pm{color:var(--mut);font-size:.85em}
.cond{font-weight:700;color:#fff}
.sess{color:var(--accent);font-size:12px;font-family:ui-monospace,monospace}
.asp{font-size:11px;color:#0b1220;border-radius:5px;padding:1px 7px;font-weight:600}
.asp.square{background:#94a3b8}.asp.landscape{background:#38bdf8}.asp.portrait{background:#f59e0b}
.asp.asis,.asp.x{background:#64748b}
.bars{display:flex;flex-direction:column;gap:8px;margin-top:6px}
.barrow{display:grid;grid-template-columns:280px 1fr 84px;align-items:center;gap:12px}
.barname{font-size:12.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.barname b{color:#fff}.barname small{color:var(--mut)}
.bartrack{background:#0b1220;border-radius:6px;height:20px;display:flex;overflow:hidden}
.seg{height:100%}
.bartotal{text-align:right;color:var(--mut)}
.legend{display:flex;flex-wrap:wrap;gap:14px;margin:12px 0 0;color:var(--mut);font-size:12px}
.legend span{display:inline-flex;align-items:center;gap:6px}
.dot{width:11px;height:11px;border-radius:3px;display:inline-block}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 0}
.chip{background:#0b1220;border:1px solid var(--line);border-radius:8px;padding:5px 10px;font-size:13px}
.chip b{color:#fff} .chip .k{color:var(--mut);margin-right:6px;font-size:12px}
.sessblock{border-top:1px dashed var(--line);padding-top:12px;margin-top:14px}
.sessblock:first-of-type{border-top:none;padding-top:4px;margin-top:8px}
details{margin-top:10px} summary{cursor:pointer;color:var(--accent);font-size:13px}
details table{margin-top:10px;font-size:13px}
.tag{font-size:11px;color:#0b1220;background:var(--accent);border-radius:5px;padding:1px 6px;margin-left:8px}
.foot{color:var(--mut);font-size:12px;margin-top:40px}
"""


def esc(x):
    return html.escape(str(x))


def asp_badge(aspect):
    cls = aspect if aspect in ("square", "landscape", "portrait", "asis") else "x"
    return f"<span class='asp {cls}'>{esc(aspect)}</span>"


def render(result_dir):
    runs = _read_csv(os.path.join(result_dir, "timings_runs.csv"))
    settings = _read_csv(os.path.join(result_dir, "settings.csv"))
    groups, order = aggregate(runs)
    setcs = settings_by_cs(settings)

    # nested ordering: condition -> session -> [variants]
    cond_order, cond_sessions, cs_variants = [], {}, {}
    for cond, sess, aspect, batch in order:
        if cond not in cond_sessions:
            cond_sessions[cond] = []
            cond_order.append(cond)
        if sess not in cond_sessions[cond]:
            cond_sessions[cond].append(sess)
        cs_variants.setdefault((cond, sess), []).append((aspect, batch))

    out = ["<!doctype html><html><head><meta charset='utf-8'>",
           "<title>ComfyUI Benchmark Report</title>",
           f"<style>{CSS}</style></head><body><div class='wrap'>",
           "<h1>ComfyUI Resolution / Upscale / Aspect Benchmark</h1>",
           "<p class='sub'>Each row is one condition × session × aspect × batch. "
           "Warm-run times in seconds (mean ± std), <b>ms/img</b> = per-image "
           "(total ÷ batch); load times from cold runs. Results accumulate.</p>"]

    # ---- Summary table ----
    if groups:
        out.append("<h2>Summary</h2><div class='card' style='overflow-x:auto'><table>")
        out.append("<tr><th>Condition</th><th>Session</th><th>Aspect</th>"
                   "<th>Batch</th><th>Dims</th><th>Total s</th><th>ms/img</th>"
                   "<th>Sampling</th><th>VAE dec</th><th>Upscale</th>"
                   "<th>Load (cold)</th><th>VRAM</th><th>Runs</th></tr>")
        for cond in cond_order:
            for sess in cond_sessions[cond]:
                for aspect, batch in cs_variants[(cond, sess)]:
                    r = groups.get((cond, sess, aspect, batch))
                    if not r:
                        continue
                    st = lambda k: _fmt(*r["stages"].get(k, (None, None)))
                    vm = r["vram"][0]
                    vram = f"{vm:.0f}" if vm is not None else "—"
                    dims = f"{r['width']}×{r['height']}" if r["width"] else "—"
                    out.append(
                        f"<tr><td class='cond'>{esc(cond)}</td>"
                        f"<td class='sess'>{esc(sess)}</td>"
                        f"<td>{asp_badge(aspect)}</td><td>{esc(batch)}</td>"
                        f"<td>{dims}</td><td>{_fmt(*r['total'])}</td>"
                        f"<td>{_fmt(*r['msimg'], dec=0)}</td>"
                        f"<td>{st('sampling')}</td><td>{st('vae_decode')}</td>"
                        f"<td>{st('upscale')}</td><td>{_fmt(*r['cold_load'])}</td>"
                        f"<td>{vram}</td>"
                        f"<td>{r['n_warm']}w/{r['n_cold']}c</td></tr>")
        out.append("</table></div>")

        # ---- Stacked bars per variant ----
        max_total = max((groups[k]["total"][0] or 0) for k in order) or 1
        present = [s for s in STAGES if any(
            (groups[k]["stages"].get(s[0], (0, 0))[0] or 0) > 0 for k in order)]
        out.append("<h2>Time breakdown (warm)</h2><div class='card'><div class='bars'>")
        for cond in cond_order:
            for sess in cond_sessions[cond]:
                for aspect, batch in cs_variants[(cond, sess)]:
                    r = groups.get((cond, sess, aspect, batch))
                    if not r:
                        continue
                    segs = []
                    for key, label, color in present:
                        m = r["stages"].get(key, (0, 0))[0] or 0
                        if m <= 0:
                            continue
                        segs.append(f"<div class='seg' style='width:{m/max_total*100:.3f}%;"
                                    f"background:{color}' title='{label}: {m:.2f}s'></div>")
                    tot = r["total"][0] or 0
                    out.append(
                        f"<div class='barrow'><div class='barname'><b>{esc(cond)}</b> "
                        f"{asp_badge(aspect)} <small>b{esc(batch)} · "
                        f"{r['width']}×{r['height']} · {esc(sess)}</small></div>"
                        f"<div class='bartrack'>{''.join(segs)}</div>"
                        f"<div class='bartotal'>{tot:.2f}s</div></div>")
        out.append("</div><div class='legend'>")
        for key, label, color in present:
            out.append(f"<span><i class='dot' style='background:{color}'></i>{label}</span>")
        out.append("</div></div>")

    # ---- Per-condition: settings + per-variant individual runs ----
    out.append("<h2>Conditions, settings &amp; individual runs</h2>")
    for cond in cond_order:
        first_rows = setcs.get((cond, cond_sessions[cond][0]), [])
        has_up = any(row["class_type"].startswith(("ImageUpscale", "ImageScale", "UpscaleModel"))
                     for row in first_rows)
        tag = "<span class='tag'>upscale</span>" if has_up else ""
        out.append(f"<div class='card'><div class='cond' style='font-size:16px'>{esc(cond)}{tag}</div>")
        for sess in cond_sessions[cond]:
            srows = setcs.get((cond, sess), [])
            out.append(f"<div class='sessblock'><span class='sess'>session: {esc(sess)}</span>")
            out.append("<div class='chips'>")
            for label, val in chips_for(srows):
                out.append(f"<span class='chip'><span class='k'>{esc(label)}</span><b>{esc(val)}</b></span>")
            out.append("</div>")
            for aspect, batch in cs_variants.get((cond, sess), []):
                r = groups.get((cond, sess, aspect, batch))
                if not r:
                    continue
                dims = f"{r['width']}×{r['height']}" if r["width"] else "—"
                msm = _fmt(*r["msimg"], dec=0)
                out.append(
                    f"<details><summary>{aspect} · b{esc(batch)} · {dims} "
                    f"— {r['total'][0]:.2f}s, {msm} ms/img "
                    f"({r['n_warm']} warm runs)</summary><table>")
                out.append("<tr><th>Run</th><th>Total s</th><th>ms/img</th>"
                           "<th>Sampling</th><th>VAE dec</th><th>Upscale</th><th>VRAM</th></tr>")
                for w in r["warm_rows"]:
                    g = lambda k, d=2: (f"{_f(w.get(k)):.{d}f}" if _f(w.get(k)) is not None else "—")
                    out.append(
                        f"<tr><td>{esc(w.get('run'))}</td><td>{g('total_s')}</td>"
                        f"<td>{g('ms_per_image',0)}</td><td>{g('sampling')}</td>"
                        f"<td>{g('vae_decode')}</td><td>{g('upscale')}</td>"
                        f"<td>{esc(w.get('peak_vram_mb') or '—')}</td></tr>")
                out.append("</table></details>")
            out.append("<details><summary>All node settings (invariant)</summary><table>")
            out.append("<tr><th>Node</th><th>Type</th><th>Input</th><th>Value</th></tr>")
            for row in srows:
                out.append(
                    f"<tr><td>{esc(row['title'])}</td><td>{esc(row['class_type'])}</td>"
                    f"<td>{esc(row['input'])}</td><td>{esc(row['value'])}</td></tr>")
            out.append("</table></details></div>")
        out.append("</div>")

    out.append("<p class='foot'>Generated by report.py from results/*.csv. "
               "Quality axes (FID/KID, CLIPScore/GenEval, pixel-purity, human "
               "2-AFC) are measured in a separate pass — this report covers "
               "speed, memory &amp; settings.</p>")
    out.append("</div></body></html>")
    return "".join(out)


def build(result_dir="results"):
    path = os.path.join(result_dir, "report.html")
    with open(path, "w") as fh:
        fh.write(render(result_dir))
    return path


if __name__ == "__main__":
    rd = sys.argv[1] if len(sys.argv) > 1 else "results"
    print(f"Wrote {build(rd)}")
