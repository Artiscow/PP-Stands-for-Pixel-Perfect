# STYLE.md — read this before editing "PP Stands for Pixel Perfect.html"

Why the doc exists and who it is for is in `AGENTS.md`. This file is the contract for how the doc is written. Read it before every editing pass and check the result against the checklist at the bottom.

**Last reconciled against the doc + CHANGELOG.md: 2026-12-27.** This file carries durable voice / formatting / structure rules and the editor spec. It does NOT carry its own copy of what is settled vs open, or the current names for decisions and routes: those live in the in-doc status board and CHANGELOG.md, which are the single source of truth. If an editing session changes a name or a lean, update those, then re-date this line. If this date looks stale, trust the doc over this file and reconcile.

## What the doc is

A learning journey. It takes a reader who knows nothing about image models and brings them to understanding how to design, train, and architect one themselves. The throughline is making the model small by constraining the domain to pixel art.

The arc:
- Chapter 1 explores the option space.
- Chapter 2 states what is settled, what is assumed, and lays out the two open routes.
- Chapter 3 validates with real measurement (and arbitrates the routes).
- Chapter 4 builds the whole thing.

The arc can stay. The voice that narrates the editing process on top of it must not exist.

## The goal being pursued

A general pixel art model that generates characters, backgrounds, objects, whole scenes, single subjects through crowded ones. It should run small and fast, and the deliverable should land at the sizes people actually use (~1024px and up).

## Settled vs open (the ledger)

**The ledger is not stored here.** What is settled, what is a lean, and what is open all live in the in-doc **status board** ("Where the project stands", top of the doc) and in **CHANGELOG.md** (under *Decisions*). Those two are the source of truth; read them at the start of a session. This file used to keep its own copy and it drifted (it named a "Fork 1" and "Route L / Route P" long after the doc had dropped both), so the copy is gone on purpose.

What stays here is only the durable *framing rules* that outlive any particular lean:

- **Never overstate what is decided.** Only scope (general pixel art) and approach (build our own small model; existing finetunes are a quality bar, never the path), plus the free and non-commercial release, are settled enough to state as decided. Everything with a stated lean is open unless the doc explicitly marks it settled. Check the status board / CHANGELOG for the current state before writing any "we have decided" language.
- **Quality-first framing.** Matching the references is the fixed constraint; size is minimized subject to it. Never phrase a compression ratio or canvas size as "sufficient" by argument; sufficiency is measured against the references (Chapter 3).
- **Leans are leans, not verdicts.** The generation-paradigm choice and the output-size choice are open questions the doc works through, not foregone conclusions. Present competing options fairly.
- **The benchmark harness** is a timing/cost instrument running stand-in checkpoints and a generic upscaler. Never present it as arbitrating output-route quality or the compression ceiling; that waits for our own VAE rungs and pixel-trained SR as ComfyUI nodes.

**Naming:** use the names the doc currently uses (check the status board). The four decisions in Chapter 1 are Decision 1 to Decision 4. Do not invent other lettered/numbered labels for the decisions or the output routes; name them in plain words. Retired namings that must NOT come back: "Fork 1-4" (now Decision 1 to 4), "Route L / Route P" and "Track A/B" (the output routes are named descriptively, e.g. the latent route and the pixel route).

## What "pixel art" means here

The detailed, painterly reference style: rich palettes, fine features, selective dithering. It is NOT low resolution retro sprite art (the chunky 32x32 / 64x64 kind). This distinction drives the resolution and data decisions, so never let the doc imply the retro-sprite meaning.

## Voice

- Default to "we" for project decisions ("we build", "we measured").
- Use neutral, descriptive voice for explaining concepts ("a diffusion model works in two stages").
- Never use "you". The doc is not instructing the reader to do tasks.

## Formatting

- Never use the em dash "—". Use a colon, comma, parentheses, or a separate sentence instead.
- En dashes in numeric ranges (4–8 steps, 832–2496) are acceptable.
- Match the existing visual system: VT323 for headings, Space Mono for labels, the established dark card palette. Inline styles only.
- Small text has a contrast of at least 4.5 to 1 against its background: `#9093aa` for labels above titles, `#8286a3` for captions and notes.

## Writing rules

1. State things plainly. No "X, not Y" framing that flags that an edit happened ("scope clarified, not widened"). Just say the thing: "Scope clarified: the goal is a general pixel art model that generates characters, backgrounds, objects, and whole scenes."
2. No filler or meta commentary. Cut lines that talk about the reader's mental state or the document itself ("keeping them separate in your head dissolves the confusion", "the answer isn't X"). Say the actual point once, clearly.
3. Every term is introduced before it is used. effective grid, repeated blocks, latent, latent cell, work stage, paint-out, sprite, VAE, distillation, quantization: explain each in plain text on first use AND add it to the glossary/tooltip data so it gets a hover definition. Do not highlight or bold a term that has not been explained.
4. Avoid unusual jargon unless defined. If a plain word works, use it.
5. Every section earns its place. No orphan summary sections. If a point matters, it lives inside the section it belongs to, expanded enough to justify itself. If it does not matter, cut it.
6. One idea per section, developed properly. Prefer fewer, fuller sections over many thin ones.
7. Explain, do not correct. Text never argues against something the page does not say, such as an older version of itself.
8. What a part needs comes before it, and each section leads into the next where it can. Readability, flow and correct information come first, so do not overcorrect. Pointing to a later section is fine.
9. Write for technical and non-technical readers alike: the idea in plain words first, the technical name and detail after it.
10. Each section opens with a short introduction that says what it is about and why it comes here.
11. Criteria, scorecards and comparisons come after the things they compare.
12. Say a point once. When two sentences make the same point, one of them goes.
13. No headings about the text itself, such as "How to read this".
14. No leading "So" when the sentence works without it.

## Structure decisions already made

- There is ONE path: build our own small model. The existing pixel finetunes (PixMania, Pixel Perfect) are not a "path to ship". They are a quality bar to match. Their permissions rule out training on their images, so never describe them as the teacher or a source of training data. The Data Factory section covers where training images do come from.
- Chapter 1 runs in this order: Latent space, Paradigm / Model / VAE, The 7 axes, the four decisions, A whole model in miniature, How words steer the picture, The pipeline. Latent space comes first because most of the document leans on it.
- The label of a decision stands above its heading, large and amber (VT323, 34px, `data-decision`). The section number is placed above the label by the page.
- Chapter 1 "Open Questions" is removed (those questions are answered later).
- The old "Mental Models" reference section is dissolved: each concept lives as a TRY IT demo at the point in the doc where it first matters.
- The two work streams are "the finetune v0 arm" and "the build". The output routes are named descriptively (the latent route and the pixel route); no lettered or Track A/B naming.
- The compression rung table lives once, in the Chapter 2 Compression Ladder; Chapter 3 only lists tested rungs + controls and points back.
- "Two Detailed Actors" lives in Chapter 5 (it is a quality/composition topic).
- The encoder comparison lives once, in Chapter 4 ("The Encoder Must Speak Prose", incl. the bake-off); the encoder decision in Chapter 1 is a short pointer.

## TRY IT demos

- Demos are illustrative, never claims of running a real model. Every demo carries a short italic honesty note stating what is simplified.
- Demos use the amber accent (#fbbf24) and a "Try it · ..." eyebrow so they are recognizable at a glance.
- Demos run real, simple algorithms on the actual reference images where possible (palette quantization, noising, block averaging, edge-autocorrelation); anything faked (attention regions, reverse denoising frames) is labelled as illustration.
- **The explanation stands before the demo.** The demo lets the reader try an idea that is already explained. If the demo has to explain it, the text before it is missing something.
- **Names:** a demo is called by its chapter and a number, such as Demo 1.4, followed by a short name in the eyebrow. The page fills in the number from the order of the demos, so never type one. In the file, mark the demo with `data-demo="key"` and `id="demo-key"`, and refer to it with `<a href="#demo-key">[demo]</a>`, which the page turns into the current name.
- **Demos work with mouse, touch and keyboard, and on a phone.** Say "pointing" or "tapping", never only "hover". Text in a chart stays readable at phone width: draw it with `_fit(canvas, height, draw)`, which keeps the drawing sharp at the width it is shown. A demo that needs time to compute says so while it works.
- Each demo sits next to the concept it teaches. Do not collect demos into a separate section.
- Micro-primers (what training does, what attention is) live inline at first use, not in a foundations chapter.

## Living-doc boards (keep these current every session)

- **Status board** (top of doc, "Where the project stands"): update the as-of date and the Settled / Leaning / Open / Next-actions columns whenever a lean changes. It is a plain styled div, NOT an <h2> (so chapter numbering stays stable).
- **Results board** (end of Chapter 3, "Results land here"): when real numbers arrive, paste them into the matching card, flip the PENDING chip to a green MEASURED chip with the session date, and correct the estimate in the text it came from.
- **Decisions** now live in `CHANGELOG.md` (under *Decisions*), NOT in the doc. The former in-doc "Decision Log" chapter was removed. When a lean is settled or reversed (including a measurement that reverses one), add a dated entry to CHANGELOG.md at the next commit or push. When a name or lean changes, also re-date the "Last reconciled" line at the top of this file.
- Layout: section paddings use clamp() and two/three-column grids use repeat(auto-fit,minmax(...)) so the doc degrades to one column on narrow screens; keep that pattern in new sections.

## Built-in editor (edit mode)

The doc edits itself. **✎ EDIT** (bottom-right) shows only on a page opened from disk or through `edit.py` (`window.pxLocal`), never on the website. It opens the editor, and SAVE writes into the real file when the page is opened through `python3 edit.py`. How to use it is in EDITING.md; this section is for changing it.

**The one idea.** Edit mode does not touch the finished page. It fetches the file, swaps `#page-wrap` for the file's own markup, and edits that. No tooltips, citation numbers, section numbers or demo output exist there, so none of them can end up in the file. DONE reloads the page and everything is built again.

- **`PxSource`** (in the page script, before `Component`) reads the markup and tags every element with its place in the file (`data-s`). Printing copies untouched elements, attributes and text straight from the file, so a save changes only the lines that were edited. An untouched page prints back byte for byte. It also reads and writes the `_TERMS` glossary, one term per line in the form `'term': 'definition',`; keep that form.
- **`PxEditor`** is everything else: controls, commands, undo, pictures, find and replace, glossary, saving. `_setupEditor()` only wires the button.
- **`edit.py`** serves the folder on this computer only and accepts two things: the whole document (`/__save`) and pictures for `assets/` (`/__asset`). Each save first copies the previous version to `.backups/` (newest 50, kept out of git). It refuses other websites, anything that does not look like the document, and a save based on an older version of the file. Without it, SAVE downloads a copy.

- **The `#px-files` block** at the very end of the file holds copies of `support.js` and the pictures, one JSON line each, so the doc works when it is opened alone from disk. `edit.py` writes it (`pack`), the editor sets it aside while editing (`PxEditor.split` / `whole`), and the script in the page head uses it. Never edit it by hand. After adding or changing a picture outside the editor, run `python3 edit.py --pack`.
- **Read pixels in demos through `loadGrid` or `this._readPixels`**, never `getImageData` directly. They return nothing when a privacy browser scrambles the colors, so a demo stays empty instead of showing a false result.
- **Load pictures in demos through `window.pxSrc('assets/…')`**, never by the bare path. It returns the copy inside the page when the doc is opened from disk, where the pixels of a separate file cannot be read. In the editor, read a picture's name with `window.pxName(src)`: a picture shown from its copy has a temporary address, and only the real file name may be saved.

Rules that keep it working:

- **Every change to the page goes through `change(fn)`** (or `begin()` / `end()` for a drag). Undo is recorded by watching the page, so a change made this way needs no undo code of its own. Changes outside the page markup, such as the glossary, use `pushRun(back, again)`.
- **Put a new element in the page first, then move existing content into it.** Moves that happen outside the page are invisible to undo.
- **Change styles with `setStyle(el, prop, value)`, never `el.style`.** The browser rewrites the whole style text when `el.style` is used, which turns a one-word change into a full-line one and hex colors into `rgb()`.
- **A text block is any element that holds text directly** (`markLeaves`). Text inside a demo's `<button>` is left alone; the HTML view can change it.
- Before saving, `problems()` reads the result back as a browser would and compares it with the screen. It also reports demo parts a script needs (`[data-...]` names used in `querySelector`) and links that lost their target.
- The page script may not contain a literal closing script tag, a closing `x-dc` tag, or an HTML comment opener, not even inside a string or a comment. Split or escape them as the existing code does.
- New building blocks go in `parts()`, new text styles in `STYLES`. Both use this doc's own inline styles.

The previous editor kept edits in browser storage (`pxdoc-v2-user-edits`, `-layout`, `-boxops`, `-dividers`) and in a `#pxdoc-baked` slot. Both are gone. If a browser still holds such drafts, MORE offers them as a download and leaves them stored. An edits JSON from that editor is applied into the markup by hand.

## Links to a section

Every heading gets an address made from its words when the page is built, such as `#latent-space`, and a click in the contents menu puts it in the address bar. A heading that is reworded gets a new address, so old links to it open at the top. `_findPlace()` goes to the place a link points to, and back to where the reader was after a reload.

## The website

`python3 site.py` makes the website version in `site/`: the page without its built-in copies, `support.js`, the pictures it uses, and a page for wrong addresses. Cloudflare runs it after every push, with the settings in `wrangler.jsonc`. Nothing in `site/` is edited or committed.

## Glossary / tooltips

The doc has a glossary object (search for the terms map near the bottom, keys like 'CLIP', 'FID'). When introducing a new term, add a plain-language entry there so the hover tooltip works, written the same way as in the text. The page finds the terms by itself, so nothing is wrapped by hand.

A term is marked the first time it appears in each section. Section headings and the contents menu stay unmarked. A longer term wins over a shorter one inside it, and a plural needs its own entry to be found.

## Pre-write checklist (run against every edit)

- [ ] No em dash "—" anywhere in the new text.
- [ ] No "you". Uses "we" or neutral voice.
- [ ] Every new or bolded term is explained in-text on first use and has a glossary entry.
- [ ] No filler, no meta commentary about the reader or the doc.
- [ ] No "X, not Y" edit-flagging phrasing.
- [ ] The section justifies its own existence; it is not an orphan summary.
- [ ] "Pixel art" never implies low-res retro sprites.
- [ ] Nothing is presented as settled except scope and build-our-own. The generation paradigm is a working assumption. Output size is the open latent-route vs pixel-route question. (Check the status board / CHANGELOG for the current state.)
- [ ] No sentence corrects something that is not on the page.
- [ ] Everything a part needs is explained before it, or it points to where it is explained.
- [ ] Sources are linked where we have them.
- [ ] New demos carry an honesty note, follow the TRY IT conventions, come after their explanation, and have been tried at phone width.
