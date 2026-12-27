# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## 2026-12-27 (light and reading versions, new noise demo)

### Added

- Three versions of the page: dark, light and reading. Reading has larger letters, shorter lines and a contrast of at least 7 to 1. The switch is in the contents menu, and changing version keeps the place on the page.
- A click in demos 1.1 and 2.3 keeps the square where it is. A second click lets it go.
- Four sources in Chapter 7 on how a picture appears out of noise.
- `backlog.md`: things to test later, starting with PixMania compared with Pixel Perfect.

### Changed

- Demo 1.2 goes from pure noise to the finished picture in 30 steps, modelled on the steps of a real SDXL model. The text above it explains why large shapes settle before fine detail.
- The controls of demos 1.1, 1.4, 2.1, 2.2 and 2.3 stay at the top of the screen while the demo is in view. Demo 1.4 shows a small copy of the face beside its buttons.
- The prompt in demo 1.5 stands closer to its picture.
- In dark and light, the text fills the width of the page.

## 2026-12-27 (readable labels, phones)

### Added

- A credit line on the small picture in the grid demo (2.1).
- `STYLE.md`: the lowest contrast for small text.
- Rows and tables that are wider than the screen fade at the edge while there is more to see.

### Changed

- Labels above titles, captions and the contents menu are lighter, with a contrast of at least 4.5 to 1.
- On a phone, small labels are larger, titles on two lines hold together, and narrow columns stand below each other.
- On a phone, the results in demos 1.1 and 2.3 stand right below the picture that is tapped.
- On a phone, the contents menu closes after a choice or a tap beside it.
- The explanation of a term closes when the page scrolls, and a long one scrolls inside its own box.
- A link to a section or a demo leaves room for the labels and the menu button.

### Fixed

- Three tables hid their last columns on a phone. They can be swiped now.
- The page was wider than small phones and slid sideways.
- Back returns to the same place in the text after following a source.
- Terms inside a few short sentences split them into columns.

## 2026-12-27 (website address)

### Added

- The address of the website, https://pp.artiscow.workers.dev, in the README and in `site.py`, so a shared link shows its picture.

## 2026-12-27 (website and public repository)

### Added

- The website: `site.py` makes it, `wrangler.jsonc` holds the settings for Cloudflare, and `assets/share.png` is the picture shown when a link to it is shared.
- Links to a section: every heading has its own address, and a reload keeps the reader's place.
- A credit line inside every picture made by others, and the makers in `FILES.md`.
- What the names PP and Pixel Perfect stand for, at the top of the document and in the README.
- Licences: CC BY-NC-SA 4.0 for the text and the project's own pictures, MIT for the code.
- `STYLE.md`: how links to a section and the website work, and five writing rules from the old working notes.

### Changed

- The document is called `PP Stands for Pixel Perfect.html`, and the menu, the first line, the tab and the footer carry the same name.
- The EDIT button shows only when the document is opened on this computer.
- On a phone the first line starts below the menu button.
- The reference pictures are called `ref-boy`, `ref-catgirl`, `ref-deer` and `ref-katana`.

### Removed

- Earlier versions of the document, the first brief, `changes.md` and everything in `uploads/`.
- Three pictures the document does not use: `ref-lava`, `ref-portrait` and `ref-village`.

## 2026-12-27

### Added

- Rules in `AGENTS.md` on commits and pushes, the changelog, and closing processes.
- `EDITING.md`: how to edit the document. `FILES.md`: what each file is.
- A picture for the README, `assets/readme.png`: a photo beside its pixel art version, and the sizes of seven models in 8-bit.
- Chapter 7: Krea 2 Turbo, Z-Image Turbo, MOSS-Image, SDXL and Stable Diffusion 1.5 among the models compared, each with a link to its 8-bit file.

### Changed

- The changelog follows Keep a Changelog. Older entries keep their form.
- `STYLE.md`: decisions go into the changelog at the next commit or push.
- `README.md` is rewritten: the idea, what the model aims for, who it is for, and how to read the document locally.
- "Precedent" compares the models in 8-bit. Anima is about the size of the model it was built on, so it shows what focus does for quality. RD Flow 64 and LiliPixel-V1 support part of the hypothesis.
- Glossary: Anima has its size in both 8-bit and 16-bit.

### Removed

- Stable Diffusion 3.5 Large from the models compared.
- Old settings and cache files in `uploads/Pixel/`.

## 2026-12-27 (latent space, new order in Chapter 1, demo names)

- **Two new sections in Chapter 1.** 1.1 "Latent space" explains the idea with a page of short notes about a picture, then how the words of a prompt get a space of their own. 1.8 "A whole model in miniature" shows a prompt steering random notes into a face, step by step, with a small model that really practises in the page. Both have sources in Chapter 7. The document used latents from its first page without explaining them.
- **New order in Chapter 1**, so that each part comes after what it needs: Latent space, Paradigm / Model / VAE, The 7 axes, the four decisions, A whole model in miniature, How words steer the picture, The pipeline.
- **Explanations stand before the demos**, and a demo no longer has to explain the idea it shows.
- **Demo names:** every demo is called by its chapter and a number, such as Demo 1.4. The numbers and the links to them are filled in by the page.
- **Decision headings** are large and amber, so the four decisions stand out.
- **Decision 1** now matches the plan: the small model that ships is built from scratch on the diffusion route, and a finetune of SD 1.5 runs beside it as a first usable version. The box still argued for finetuning alone.
- **Text pass over the whole document:** sentences that argued against something no longer on the page are gone, places that disagreed with each other are brought in line, and guesses are worded as guesses.
- **Correction in 5.3:** half of a 1024×1024 picture is about 512×1024, not 512×768. Splitting the picture down the middle halves the width and leaves the height.
- **Tooltips** mark a term the first time it appears in each section, not every time, and no longer in section headings or the menu. This halves the marks, from about 1,250 to 632. Several glossary entries are new or clearer.
- **Demos improved:**
  - One pixel at a time (1.3) runs at the 30 predictions a second it states (it ran at about 200), with a button for 8×.
  - The prompt demo (1.5) works by tap and keyboard as well as mouse.
  - Fewer steps (1.6) has a third run, the teacher with only 4 steps, which misses the picture. That is the reason a student is needed.
  - The charts in 1.6 and the grid measurement (2.1) can be read on a phone.
  - Grid-snap (2.3) has a close-up that shows uneven pixels against even ones, and says when it is computing.
  - Dithering (2.4) has a slider that shrinks the pixels until the weave reads as a blend.
  - Press generate (4.1) shows the backbone working on a coarse picture and the decoder painting the full one, and on a phone it follows the part that is working.
  - The loss curve in The pipeline says that it is drawn, not measured.
- **Scrollbars** of the contents menu and the glossary follow the page's colours.
- **`STYLE.md`** now holds the rules behind these changes: order, explanation before the demo, demo names, decision headings, tooltips once per section, and demos that work on a phone.
- **`concepts.md`** is new: a table of every concept, where it is first mentioned, where it is explained and what it depends on.

## 2026-12-27 (new opening, colour demo, British spelling)

- **The top section is rewritten.** It opens with the question the project answers, "How does an image model work, and what does it take to design, build and train one?", then states the hypothesis, what follows from it, and what is settled.
- **The hypothesis has a new wording**, used both at the top and as the Chapter 2 thesis: a model that only makes pixel art has far less to learn, and a pixel art image uses a fraction of the colours and pixels of any other image, so the model should be a fraction of the size and still make detailed images. The old wording measured the model against finetunes without giving the reason. Running on ordinary hardware is a consequence of the hypothesis, so it is no longer phrased as the question.
- **Precedent:** the sizes now compare the image model alone at 16-bit, from the published files: Anima 4.2GB, Z-Image 12.3GB, Stable Diffusion 3.5 Large 16.3GB. Added RD Flow 64 and LiliPixel-V1, which appeared after the project started and prove part of the hypothesis. Both stop at 64×64. RD Flow's makers say a version for 16 to 256 pixels is next.
- **"The real risk" is now "The tricky part"**: making our own data is difficult, but it does not put the project at risk.
- **Colour demo (Chapter 2, "Grid-snap, then quantise"):** a live table counts pixels, colours and uncompressed size for each step, the palette goes up to 256 colours (was 64), and the grid is 256 wide (was 104) so the detail stays visible. The example picture goes from about 252,000 colours to 256, and to about 1/70 of the data. The demo says what this does not prove: fewer colours alone do not make a model small.
- **British spelling** throughout the document and its glossary. Titles of papers keep their own spelling.
- **Sources and glossary:** the sizes in the Precedent box link to their sources, with a new group in Chapter 7 for the models compared. LiliPixel-V1's published file is 0.76GB at 32-bit; the 0.4GB is that size converted to 16-bit, to compare it fairly. New glossary entries: LLM, text encoder.
- **`AGENTS.md`:** added the rule on GB English.

## 2026-12-26 (purpose written down)

- **Added `AGENTS.md`**, which states what the project is for: the author learns how image models are designed, structured and trained by building one. The document is written for the author first, and a stranger starting from zero should be able to follow it. STYLE.md and README point to it.

## 2026-12-26 (the doc works as one file)

- **Double-clicking the html now gives the whole doc**, demos and pictures included. Only saving needs `python3 edit.py`.
- **What was wrong:** Brave is installed as a Flatpak app without access to the project folder, so it received the html alone, without `support.js` and the pictures. Browsers also do not let a page opened from disk read the pixels of separate picture files, which most demos need.
- **How it works:** the end of the file holds copies of `support.js` and the five pictures, refreshed by `edit.py` at each start and save, or with `python3 edit.py --pack`. PNGs are stored as lossless WebP, with the same pixels. The file grew from 0.5 to 7 MB; the files in `assets/` stay the originals.
- **Mullvad Browser** (and Tor Browser) return random colors when a page reads a picture. The demos drew stripes there and the grid check gave a wrong answer. The page now tests for this, leaves those demos empty and says why. With reading allowed, the grid check gives the same numbers as in Brave.
- **Saving:** Ctrl+S pressed while a save is still running was ignored. It now waits and saves what was added since.
- **Backups** in `.backups/` leave the copies out, so they stay small. A restored backup gets them back at the next start of `edit.py`.

## 2026-12-26 (snapped references)

- **Snapped copies of the four references** at 128, 192, 256 and 320 art-pixels wide, in `assets/snapped/`, with one `compare-<name>.png` sheet per picture. Made by `benchmark/snap_references.py`. Each cell takes the color most of it agrees on, so nothing is blended and no new colors appear.
- **What the sheets show:** 128 loses small features (eyes, lips, the barcode tattoo, small bubbles), 192 keeps the shapes but simplifies faces, 256 keeps nearly all of it, and 320 adds little over 256. Average closeness to the originals is 20.9, 22.7, 23.8 and 24.7 dB.
- **Still open:** whether the quality bar is the originals or a snapped set, and at which width.

## 2026-12-26 (editor and grid demo)

- **New editor.** It replaces the text and layout editors and works on the file's own markup, so what is edited is what gets saved. Text, blocks, styles, tables, pictures, sections, the glossary, find and replace, an HTML view, and one undo for all of it.
- **Saving into the real file:** `python3 edit.py` opens the doc with SAVE writing the v2 file directly. Only edited lines change, the previous version goes to `.backups/`, and a file that changed on disk is never overwritten without asking. Without the helper, SAVE downloads a copy.
- **Changed from the old editor:** boxes now move within the page flow instead of floating at fixed positions, which is what made them overlap. Edits no longer live in browser storage, the `#pxdoc-baked` slot is gone, and SAVE EDITS / LOAD EDITS are replaced by saving the file. Old drafts still in a browser can be downloaded from MORE. The "apply my layout" to-do is no longer needed.
- **Grid demo:** added the elf, a picture on exact 8px blocks, as a control. The sliding-grid check now runs live next to the edge-repeat estimate and decides the verdict: the elf moves 14 dB at 8px, the four references less than 1 dB at every size.

## 2026-12-26

Correction pass on the v2 doc after a full audit (facts, arithmetic, sources, demos).

- **References:** the four Pixel Perfect images have no true pixel grid. Sliding a block grid over them changes the fit by less than 1 dB, against 13 dB for `ref-elf`, which has exact 8px blocks. The 104 to 312 figures stay as rough detail estimates.
- **Cost math:** attention is now counted. Against 32×, the 16× rung is ~7× the work (was 4×) and 8× is ~76× (was 16×). The text now separates work per image (set by the latent) from parameter count (set by width and depth), and explains channels and patch size.
- **Sizes:** Gemma 4 E2B is ~4.65B stored and ~2.3B active (was "~2B eff"); T5-base's encoder is ~110M (was ~220M); the custom backbone needs a width of 640 for 60 to 90M; the ship ceiling is ~120M / 240MB / 60MB; the whole pipeline is ~1.3 to 2.4GB at int4.
- **Data factory:** rewritten around a converter, a plain tool and a teacher, with a card on source art, rating tags and licensing.
- **Compression test:** the stretch rung is 64× (48× does not divide the image sizes). KID leads and FID needs 2,048+ images. The 55% bar needs roughly 600 judgements.
- **Prior art:** added RD Flow 64 and LiliPixel-V1, and narrowed "nobody has shipped this". Added recent papers that question the need for a large text encoder.
- **Other fixes:** Anima's origin and size, model authors, two paper titles, flow matching's training target, T5's training data, and about 20 glossary entries. New entries: PSNR, velocity, patch size, teacher, converter, VLM.
- **Demos:** the sword highlight follows the blade; grid-snap keeps one existing color per cell instead of blending; the ladder shows work including attention; the grid demo no longer claims agreement on weak evidence.
- **Layout:** two boxes no longer push the page sideways on phones.
- STYLE.md reconciled: the finetunes are a quality bar only.

## 2026-12-08

- Removed 14 pasted screenshots from `uploads/` (about 5 MB). They were visual feedback from editing sessions, and no file in the repo references them. The reference images in `assets/` and the other files in `uploads/` are unchanged.
  - Glossary tooltip covering the text below it (1): `pasted-1781995799803-0.png`
  - Intro card overlap and section spacing in the layout editor (9): `pasted-1783442882640-0.png`, `pasted-1783443435033-0.png`, `pasted-1783444286969-0.png`, `pasted-1783444547085-0.png`, `pasted-1783444968599-0.png`, `pasted-1783445510206-0.png`, `pasted-1783445893646-0.png`, `pasted-1783446368196-0.png`, `pasted-1783446769157-0.png`
  - Help text to cut from the edit and layout panels (1): `pasted-1783917921572-0.png`
  - Page views of the title, intro cards, and "Paradigm, Model, VAE" section (3): `pasted-1783920824488-0.png`, `pasted-1783920832731-0.png`, `pasted-1783920850571-0.png`

## 2026-07-13

- STYLE.md reconciled against the doc and this changelog. It had drifted: it still
  named a "Fork 1" and called "Route L / Route P" the doc's only lettered fork, long
  after both namings were retired (see 2026-07-02 below), which caused stale guidance.
  Fixes: removed STYLE.md's own copy of the settled/open ledger (it now points to the
  in-doc status board + this file as the single source of truth), purged every
  Fork/Route L-P/Track A-B reference and added a "retired namings" guard, and added a
  dated "Last reconciled" freshness marker at the top. Added a working scratchpad,
  `changes.md`, for the in-progress editing pass (writing-style notes + the planned
  "7 Axes" section move).
- Applied browser edits into the source (so they survive export): the intro rewrite, and the "Why it SHOULD work" card (heading + rewritten body). The rest of the text edits were already present in the source from earlier sessions.
- Removed the in-doc **Decision Log** chapter (and the status-board pointer to it). Decisions are now tracked in this changelog under *Decisions* below.
- Fix: editing a box's text no longer freezes the whole box into a static HTML snapshot. Text edits now apply **per leaf** — edited boxes keep their live React nodes, so they stay editable by the normal editor (no need to enter EDIT mode) and interactive widgets inside them (e.g. the denoise demo's canvas/slider) survive instead of being wiped.
- Image tool: **+ IMAGE** uploads an image and places it as a floating item — move, resize, rotate 90° (↻), and crop (⛶). Rotate/crop bake into the item's image data so they persist, undo/redo, and export.
- Offline fonts: **SAVE AS HTML** now inlines Google Fonts (the CSS plus each woff2 as a data URI) so headings/labels render with no network.
- Cleaner panels: removed the help-text paragraphs from the edit and layout panels.
- Redo: ⌘/Ctrl+Shift+Z (or Ctrl+Y) re-applies an undone layout change.
- Save as HTML: **SAVE AS HTML (WITH EDITS)** downloads a standalone HTML copy with your edits baked into a `#pxdoc-baked` slot (runtime inlined), so it opens on its own — no separate JSON import.
- Baked-edits slot: the file reads baked-in edits as defaults; localStorage drafts override them. This is what "apply my layout" writes into.
- Save/Load edits: export all edits to a portable JSON file and re-import them.
- ⌘/Ctrl+Z undo for layout ops (move, resize, delete, add, box text, divider drags).
- Merged the separate "Edit Text" and "Layout" buttons into one **EDIT** toggle.

## Earlier

- Layout editor: add / move / resize / delete floating boxes, section-divider spacing, localStorage persistence.
- Text edit mode with format toolbar and per-element persistence.

## Decisions

Every settled or reversed position, newest first. (Moved out of the doc's former "Decision Log" chapter — decisions live here now.)

- 2026-12-26: The finished model will be free and non-commercial (settled).
- 2026-12-26: Pixel Perfect dropped as teacher, since its CivitAI permissions rule out training on its images. It stays the quality bar. Same for PixMania.
- 2026-12-26: Lean for training images: a converter redraws existing art, a plain tool makes the grid and palette exact, a teacher fills gaps. To be tested side by side on about 100 safe images.
- 2026-12-26: Lean for source art: anime and cartoon, SFW and NSFW, tagged by rating with safe as the default. Sexual content involving minors or characters who look underage is excluded.
- 2026-12-26: Opened: whether the model is compared with the references as they are, or with copies snapped to a true grid.
- 2026-07-02 — First training run settled: a one-scenario PoC (Stage 0 smoke test on a few hundred Pixel Perfect images, then a Stage 1 generalization pass at 2–10k) runs before the full curriculum.
- 2026-07-02 — Teacher swapped: Pixel Perfect replaces PixMania as the data-factory teacher and quality bar (PixMania's pixel structure was visibly weaker).
- 2026-07-02 — Encoder lean moved from T5-base to Gemma 4 E2B, with a bake-off against T5-base required before locking.
- 2026-07-02 — Dropped "Track A/B" naming (now "the finetune v0 arm" and "the build"); the two output routes shed their "L/P" letters (now the latent route and the pixel route).
- 2026-07-01 — Output size reframed as open: latent route vs pixel route (pixel-space + SR ladder); Chapter 3 arbitrates.
- 2026-07-01 — Diffusion downgraded from settled to working assumption; Decision 1 stays open.
- 2026-06-26 — Field note: 256px deliverables look starved and photo upscalers smudge fine features; first push toward keeping the deliverable large.
- 2026-06 — Scope reversed from "start narrow, one game style" to general (characters, scenes, objects, at the references' painterly detail).
- 2026-06 — Fine-tuning rejected as the path (a finetune is the size of its base model); kept as the data factory and quality bar.
