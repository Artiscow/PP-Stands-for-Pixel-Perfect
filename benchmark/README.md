# ComfyUI Resolution / Upscale Benchmark

A zero-dependency harness that drives ComfyUI over its HTTP + WebSocket API to
measure the time cost of generating at different resolutions, with and without a
pixel-space upscale pass. It produces raw CSVs **and** a readable, self-contained
HTML report.

It is built for an empirical comparison across resolutions:

| Condition      | Sampling res | Upscale pass | Final res |
|----------------|--------------|--------------|-----------|
| `native256`    | 256          | none         | 256       |
| `up256`        | 256          | model        | 512       |
| `native512`    | 512          | none         | 512       |
| `up512`        | 512          | model        | 1024      |
| `native1024`   | 1024         | none         | 1024      |
| `up1024`       | 1024         | model        | 2048      |

Condition names are taken from the workflow **filenames** — use whatever names
you like; the table above is just the intended setup. To add or remove a
condition you just add or remove a workflow file. **No code changes are needed
to add 1024 (or any other resolution).**

> **Scope:** pixel-space upscaling only (e.g. `ImageUpscaleWithModel` with an
> ESRGAN-type model, optionally followed by an `ImageScale` resize). No img2img /
> latent second-pass is involved.

### "True use" sweep — aspect ratio & batch

Real generations are rarely 1:1, so testing only square gives misleading
numbers. Each workflow is therefore **swept over aspect ratio and batch size**
automatically — the harness overrides the `EmptyLatentImage` node, so you do
**not** export a separate workflow per shape:

- **Aspects** (`ASPECT_PRESETS`): `square`, `landscape`, `portrait`, using the
  **dimensions the popular platforms actually expose** (see below) rather than a
  computed ratio — so the numbers reflect what users really generate.
- **Batch** (`BATCH_SIZES`): `[1, 4]`, per the plan's Speed axis. The report adds
  an **ms/img** column (= total ÷ batch) so batch-4 throughput is comparable.

#### What platforms use (why these dimensions)

We don't invent our own aspect sizes — we follow the de-facto standards. CivitAI's
on-site generator (both `civitai.com` and the `civitai.red` mirror run the same
generator) offers exactly **Square / Landscape / Portrait**, and the non-square
presets are **3:2 / 2:3**. SDXL and Flux finetunes use the 1024 training buckets.
That gives the per-rung dimensions the harness uses:

| Rung | Square | Landscape | Portrait | Source |
|------|--------|-----------|----------|--------|
| **256** | 256×256 | 384×256 | 256×384 | 3:2, extrapolated (no native 256 model) |
| **512** | 512×512 | 768×512 | 512×768 | SD1.5 / CivitAI preset (exact 3:2) |
| **1024** | 1024×1024 | 1216×832 | 832×1216 | SDXL / Flux / CivitAI bucket (~3:2) |

Note the two real-world conventions differ: SD1.5 keeps the **short side = base**
and extends the long side (768×512 has ~1.5× the pixels of 512²), while the SDXL
buckets hold **area ≈ constant** (~1 MP). We mirror each platform at its own rung
rather than forcing one rule, because the goal is *true use*, not a clean
controlled ratio. A workflow whose square size isn't 256/512/1024 falls back to a
3:2 constant-area shape rounded to /64.

So one `native512.json` file yields 6 measured variants (3 aspects × 2 batches).
With 6 condition files that's 36 variants. **Total generations ≈ conditions ×
aspects × batches × (COLD_RUNS + WARM_RUNS)** — trim `ASPECT_PRESETS`,
`BATCH_SIZES`, or `WARM_RUNS` if that's too much wall-clock, or set
`SWEEP_LATENT = False` to run each workflow at its own size verbatim.

### What this harness does *not* measure

The empirical plan also calls for **quality** axes — FID/KID (fidelity),
CLIPScore / GenEval (prompt match & attribute binding), pixel-purity
(grid-alignment + color count), and a blind human 2-AFC. Those are a **separate
measurement pass** on the generated images, not timing, and are out of scope
here. This harness covers the plan's **Speed** and **Memory** axes plus a full
settings record, so each timed run can be lined up with the quality scores later
(same seeds, same prompts, recorded per session).

---

## What it records

For every run the harness writes three artifacts to `results/`, plus an HTML
report. **Results accumulate across runs** — see [Sessions](#sessions--accumulating-results).

### 1. Settings — `settings.csv` + `settings_<condition>__<session>.json`
A flat dump of **every node's inputs** so each run is fully reproducible:

- **KSampler / KSamplerAdvanced** — steps, cfg, sampler_name, scheduler, seed, denoise
- **EmptyLatentImage** — width, height, batch_size
- **VAEDecode / VAEDecodeTiled** — tile_size and related tiled-VAE settings
- **UpscaleModelLoader** — upscale model name (e.g. `4x-UltraSharp.pth`)
- **ImageUpscaleWithModel** — the model-based upscale node
- **ImageScale / ImageScaleBy / LatentUpscale** — `upscale_method`
  (nearest/bilinear/lanczos/…), `scale_by`, target width/height
- **CheckpointLoaderSimple / VAELoader / CLIPLoader / LoraLoader** — model files
- **CLIPTextEncode** — the positive/negative prompt text
- …and any other node in the graph.

Literal values are recorded as-is; wired inputs appear as `<- node X.Y`.
The `settings_<condition>__<session>.json` file is a verbatim copy of the
API-format workflow — the canonical reproducible record for that session.

### 2. Per-node timings — `timings_long.csv`
One row per **(session, condition, run_type, run, node)**:

| column        | meaning                                            |
|---------------|----------------------------------------------------|
| `session`     | session label (timestamp or your own)              |
| `condition`   | workflow name                                      |
| `aspect`      | `square` / `landscape` / `portrait` (or `asis`)    |
| `batch`       | batch size for this variant                        |
| `run_type`    | `cold` or `warm` (see below)                       |
| `run`         | run index                                          |
| `node_id`     | node id in the workflow                            |
| `class_type`  | node class (e.g. `KSampler`)                       |
| `title`       | node title (or class if untitled)                  |
| `stage`       | coarse stage bucket (see `STAGE_MAP`)              |
| `duration_s`  | execution time of that node                        |
| `cached`      | `True` if the node was cached (load was skipped)   |

### 3. Per-run rollup — `timings_runs.csv`
One row per run, ready to pivot for mean ± std:

| column                | meaning                                   |
|-----------------------|-------------------------------------------|
| `session`             | session label                             |
| `condition`           | workflow name                             |
| `aspect`              | `square` / `landscape` / `portrait`       |
| `batch`               | batch size                                |
| `width`, `height`     | actual latent dims used for this variant  |
| `run_type`            | `cold` / `warm`                           |
| `run`                 | run index                                 |
| `total_s`             | wall-clock from `execution_start` to end  |
| `ms_per_image`        | `total_s × 1000 ÷ batch` (per-image cost) |
| `peak_vram_mb`        | peak GPU memory during the run (optional) |
| `load_model`          | Σ checkpoint/VAE/CLIP/LoRA loader time    |
| `load_upscale_model`  | Σ upscale-model loader time               |
| `conditioning`        | Σ CLIP text encode time                   |
| `latent`              | Σ empty-latent time                       |
| `sampling`            | Σ KSampler time                           |
| `vae_decode`          | Σ VAE decode time                         |
| `vae_encode`          | Σ VAE encode time                         |
| `upscale`             | Σ upscale-node time                       |
| `save`                | Σ save/preview time                       |
| `other`               | anything unmapped                         |

### 4. HTML report — `report.html`
A single self-contained page (open in any browser). It contains:

- **Summary table** — one row per *condition × session × aspect × batch*: dims,
  total, **ms/img**, sampling, VAE decode, upscale, cold-load, peak VRAM, all as
  `mean ± std`. Aspect shown as a colored badge.
- **Time breakdown** — stacked horizontal bars (one per variant, all on the same
  scale) with a color legend, so the upscale segment and the cost of higher
  resolution / larger batch are visible at a glance.
- **Conditions, settings & individual runs** — per condition, each session shows
  its invariant settings as chips (checkpoint, steps, cfg, sampler, scheduler,
  seed, **upscale model + method**, prompt), then a collapsible per *aspect ×
  batch* variant listing **every individual warm run**, plus the full
  node-settings table.

The report regenerates automatically at the end of each benchmark, or run
`python3 report.py results` anytime.

---

## Sessions — accumulating results

Every invocation is tagged with a **session** label, and results are **appended**
to the CSVs (`APPEND_RESULTS = True`). This means:

- **Benchmark on different days into one report.** Run `native256`/`up256` today
  and `native1024`/`up1024` next week — both appear in the same report. The
  report reads *all* accumulated rows regardless of which workflow files are
  currently in `workflows/`.
- **Re-runs are kept separate, not averaged.** Running the same condition again —
  e.g. with a different prompt — creates a new session row, with its own timings,
  bars, and prompt chip. Nothing is silently merged.
- **Individual runs are preserved.** Each session lists every warm run in the
  report, so you can see run-to-run variance directly.

Set the session label one of three ways (first wins):

```bash
python3 comfy_benchmark.py "elf-prompt-test"   # 1. CLI argument
# 2. SESSION_LABEL = "..."  in the config block
# 3. default: a timestamp like 2026-06-23_141502
```

To start a **fresh** benchmark (e.g. after the bundled dummy data, or to discard
old results), clear the folder first:

```bash
rm results/*.csv results/*.json results/report.html
```

(Or set `APPEND_RESULTS = False` to overwrite on the next run instead.)

> **Note:** the repo ships with **dummy data** in `results/` so you can preview
> the report. Delete it (command above) before collecting real numbers, since the
> harness appends.

---

## Cold vs warm — how load time is separated

Model loading only happens on the **first** execution after models are unloaded.
The harness measures this deliberately:

- **Cold run** (`COLD_RUNS`, default `1`): calls `POST /free` to unload models,
  then runs once. The loader nodes actually execute, so `load_model` /
  `load_upscale_model` reflect **real load cost** (note: a second cold load may
  hit OS page cache and read faster than the first-ever load from disk).
- **Warm runs** (`WARM_RUNS`, default `10`): models stay cached. Loader nodes
  report `cached=True` with `0s`, so you measure **pure sampling + VAE decode +
  upscale**.
- The first warm run is discarded by default (`DISCARD_FIRST_WARM`) to skip CUDA
  autotuning / allocator warm-up.

Reporting cold and warm separately is the whole point — mixing them is the most
common mistake in this kind of comparison.

### How timings are captured
The harness listens on ComfyUI's `/ws` WebSocket and timestamps events locally:

- `execution_start` → start of total wall-clock
- `executing {node}` → a node's duration = gap until the next `executing` event
- `execution_cached {nodes}` → those nodes are marked cached (0 s)
- `execution_success` / `executing {node: null}` → end

ComfyUI runs each node to completion before emitting the next event, so these
gaps are accurate per-node times.

---

## Requirements

- Python 3.8+ (standard library only — no `pip install` needed).
- A running ComfyUI instance.
- Optional: `nvidia-smi` on `PATH` for `peak_vram_mb` (silently skipped if absent).

---

## Setup

1. **Export workflows in API format.** In ComfyUI:
   - Settings → enable **Dev mode**.
   - Open each workflow and click **"Save (API Format)"**.
   - This produces an *API-format* JSON (a flat map of node-id → node). The
     harness rejects ordinary UI exports (which have a top-level `nodes` list).

2. **Drop the JSONs in `workflows/`.** The **filename becomes the condition
   name**, e.g.:

   ```
   benchmark/workflows/native256.json
   benchmark/workflows/up256.json
   benchmark/workflows/native512.json
   benchmark/workflows/up512.json
   benchmark/workflows/native1024.json
   benchmark/workflows/up1024.json
   ```

   You don't need all of them at once — run whichever are present; results
   accumulate.

3. **Start ComfyUI.**

---

## Running

```bash
cd benchmark
python3 comfy_benchmark.py                 # session = timestamp
python3 comfy_benchmark.py "1024-test"     # session = "1024-test"
```

Console output per run looks like:

```
Session : 1024-test  (append)
=== up1024 ===
    cold run 0: total= 35.20s  sampling=21.80  vae_decode= 2.35  upscale= 9.10  load= 2.10  vram=15240MB
    warm run 0: (discarded warmup)
    warm run 1: total= 33.41s  sampling=21.82  vae_decode= 2.35  upscale= 9.09  load= 0.00  vram=15238MB
    ...
```

Results stream to the CSVs (flushed after every run, so a crash mid-benchmark
keeps the data so far), and the report is rebuilt at the end.

---

## Configuration

All knobs are at the top of `comfy_benchmark.py`:

| Setting              | Default          | Purpose                                            |
|----------------------|------------------|----------------------------------------------------|
| `SERVER`             | `127.0.0.1:8188` | ComfyUI host:port                                  |
| `WORKFLOW_DIR`       | `workflows`      | folder of API-format `*.json`                      |
| `RESULT_DIR`         | `results`        | output folder                                      |
| `APPEND_RESULTS`     | `True`           | append to existing CSVs (vs. overwrite)            |
| `SESSION_LABEL`      | `None`           | session label; `None` → timestamp (CLI arg wins)   |
| `COLD_RUNS`          | `1`              | runs after unloading models (load-time capture)    |
| `WARM_RUNS`          | `10`             | cached runs (gen/upscale-time capture)             |
| `DISCARD_FIRST_WARM` | `True`           | drop first warm run (warm-up)                      |
| `FREE_BEFORE_COLD`   | `True`           | `POST /free` before each cold run                  |
| `RESEED_EACH_RUN`    | `False`          | randomize seed per run (else use workflow's seed)  |
| `RUN_TIMEOUT_S`      | `600`            | abort a run after this many seconds                |
| `SWEEP_LATENT`       | `True`           | sweep aspect × batch (else use workflow's latent)  |
| `ASPECT_PRESETS`     | per-rung dims    | platform-standard square/landscape/portrait dims   |
| `BATCH_SIZES`        | `[1, 4]`         | batch sizes to test (Speed axis)                   |
| `VRAM_POLL`          | `True`           | poll `nvidia-smi` for peak VRAM                    |
| `VRAM_GPU_INDEX`     | `0`              | which GPU to poll                                  |
| `STAGE_MAP`          | (dict)           | `class_type` → stage bucket                        |

### `STAGE_MAP`
Maps each node class to a coarse stage for the rollup columns. It covers the
common nodes; any class not listed lands in `other`. If your upscale workflows
use a node that isn't mapped, add it here so it counts toward the right stage.

### Report chips (`HIGHLIGHT` in `report.py`)
The headline chips in the report are driven by the `HIGHLIGHT` list. It covers
the standard sampler/loader/upscale params (including upscaler model + method).
If a custom node has a param you want promoted to a chip, add a
`(class_type, input, label)` line there.

---

## Methodology notes

To make the numbers comparable across conditions:

- **Hold everything constant except the variable.** Same checkpoint, sampler,
  scheduler, steps, cfg, and prompt across the native/upscale pair you're
  comparing. Only resolution and the presence of the upscale node should differ.
- **Compare matched outputs.** `up256 → 512` should be read against `native512`,
  and `up512 → 1024` against `native1024` — at the **same aspect and batch**.
  Comparing different final resolutions or shapes compares different deliverables.
- **H1 (efficiency) reads straight off the report.** `ms_per_image` and
  `peak_vram_mb` together give the plan's "images-per-second-per-GB"; compare the
  256+SR pipeline (`up256`) against `native512` per aspect/batch bin.
- **Average, don't single-shot.** Use `WARM_RUNS ≥ 10` and report mean ± std from
  `timings_runs.csv`, not one run.
- **Watch VRAM, not just time.** The real trade-off between native-high-res and
  low-res+upscale is often peak memory — `peak_vram_mb` captures it. Native 1024
  (especially SDXL) is the most likely to OOM; that's where `VAEDecodeTiled` and
  its `tile_size` matter, and both are recorded.
- **Raise `RUN_TIMEOUT_S`** for 1024+ if a run plus upscale approaches 600 s.
- **Pair timing with a quality metric.** A faster pipeline that looks worse is
  not "better"; record an image-quality measure alongside these timings.

---

## Output files

```
results/
├── settings.csv                          # flat dump of every node input, all sessions
├── settings_<condition>__<session>.json  # verbatim API workflow per session
├── timings_long.csv                      # per-node timing, every run
├── timings_runs.csv                      # per-run totals + per-stage sums + peak VRAM
└── report.html                           # the readable report (open in a browser)
```

### Quick analysis
Pivot `timings_runs.csv` by `condition` + `session`, then take the mean and std
of each stage column. For example, in pandas:

```python
import pandas as pd
df = pd.read_csv("results/timings_runs.csv")
warm = df[df.run_type == "warm"]
print(warm.groupby(["condition", "aspect", "batch", "session"])[
    ["total_s", "ms_per_image", "sampling", "vae_decode", "upscale", "peak_vram_mb"]
].agg(["mean", "std"]))
```

---

## Troubleshooting

| Symptom                                   | Fix                                                       |
|-------------------------------------------|-----------------------------------------------------------|
| `No workflows in ./workflows/`            | Export API-format JSONs into `workflows/`.                |
| `looks like a UI export`                  | Re-save with **"Save (API Format)"**, not the plain save. |
| `WebSocket upgrade failed`                | Check `SERVER` host:port and that ComfyUI is running.     |
| `peak_vram_mb` blank                      | `nvidia-smi` not found, or set `VRAM_POLL = False`.       |
| Loader times are 0 on a cold run          | Confirm `/free` is reachable; some forks rename it.       |
| A node lands in `other`                   | Add its `class_type` to `STAGE_MAP`.                      |
| Old/dummy data in the report              | Clear `results/` (see Sessions) before real runs.         |
| `node error` / `run exceeded timeout`     | Run the workflow manually in the UI; raise `RUN_TIMEOUT_S`.|
| Native 1024 OOMs                          | Use `VAEDecodeTiled`; lower batch; smaller `tile_size`.   |
```
