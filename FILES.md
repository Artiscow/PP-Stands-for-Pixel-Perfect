# The files

| File | What it is |
|---|---|
| `PP Stands for Pixel Perfect.html` | The document. All editing happens here. |
| `AGENTS.md` | What the project is for and how to work on it. Read first. |
| `STYLE.md` | How the document is written, how its demos work, and how its editor is built. |
| `CHANGELOG.md` | What changed and why, including decisions. |
| `concepts.md` | A table of the concepts: where each is first used and where it is explained. |
| `backlog.md` | Things to test or do later, and what each answer decides. |
| `README.md` | What the project is, and how to read the document. |
| `EDITING.md` | How to edit the document. |
| `FILES.md` | This list. |
| `edit.py` | Opens the document with saving switched on. |
| `support.js` | The code the page runs on. Generated, not edited by hand. |
| `site.py` | Makes the website version of the document in `site/`. Cloudflare runs it after every push. |
| `wrangler.jsonc` | The settings Cloudflare needs to publish the website. |
| `LICENSE`, `LICENSE-CODE` | The licences: CC BY-NC-SA 4.0 for the text and the project's own pictures, MIT for the code. |
| `.gitignore` | What stays out of GitHub, such as `site/`. |
| `assets/` | The pictures in the document. `assets/snapped/` holds the reference pictures redrawn on a true pixel grid at several widths. The `ref-` pictures were made by others and shared on Civitai: `ref-boy` by AiliotAlderson, `ref-elf` by MailTain1244, the rest by mommymia. |
| `benchmark/` | A script that times image generation in ComfyUI at different sizes, and the script that makes the snapped pictures. See `benchmark/README.md`. |
