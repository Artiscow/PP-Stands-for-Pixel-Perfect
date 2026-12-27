# Backlog

Things to test or do later. Each entry says what the question is, what is already known, and what the answer decides.

## Compare PixMania with Pixel Perfect

**The question:** which of the two gives the cleaner pixel grid, and does that come from the model or from a LoRA?

**Why it matters:** the document calls PixMania the weaker of the two (2.3 Build our own, small, and the reference list in Chapter 7). The elf is our only reference on an exact pixel grid, and it was made with PixMania.

**What is known:** these settings are stored in the picture files. The last row is the grid check of demo 2.1: how far the fit moves when the grid slides. A high number means an exact grid.

| | Elf | Boy | Katana, catgirl, deer |
|---|---|---|---|
| Model | Lox's Mix PixMania V-3.0 | Pixel Perfect v2.0 | Pixel Perfect v2 |
| LoRAs | Pixel Art LoRA [ Noob \| IL ], noob vpred 1.0 v2 (1.0)<br>Stabilizer IL/NAI/CK, illus01 v1.23 (0.8)<br>Xenopavilia Style (0.75) | none | none |
| Embeddings | Smooth Embeddings, positive and negative | none | lazypos |
| Sampler | DPM++ 2S a | DPM++ 2M Karras | DPM++ 2M Karras |
| Steps, CFG | 23, CFG 3 | 30, CFG 4 | 30, CFG 5 |
| Size | 832 × 1216 | 832 × 1216 | 832 × 1216, then hires fix 1.5× at strength 0.6 |
| Grid check | 14.0 dB | 0.8 dB | 0.6 to 0.9 dB |

**The LoRA and the base model:** the elf's version of the Pixel Art LoRA was made for Noob v-pred. [Tensor.Art lists Pixel Perfect v2](https://tensor.art/models/952615518437638585) as an Illustrious model, so the LoRA may work less well there.

**What we suspect:** the Pixel Art LoRA makes the grid. The boy has no hires fix and is still not on an exact grid, so leaving out the hires fix is not enough by itself. The elf also had two other LoRAs, embeddings, another sampler, fewer steps and a lower CFG, and any of these could have a part in it. This is a guess until it is tested.

**How to test it:** three or four seeds for each test, because a single picture can be luck. The same prompt, size and seeds every time.

1. The elf's own settings with new seeds, to see whether the clean grid comes back at all

The other tests all use DPM++ 2M Karras, 30 steps and CFG 4, with one thing changed at a time:

2. Pixel Perfect alone
3. Pixel Perfect with the Pixel Art LoRA
4. PixMania alone
5. PixMania with the Pixel Art LoRA
6. The best of tests 2 to 5 with hires fix, to see whether it breaks the grid

If test 1 gives a clean grid and test 5 does not, the elf's other extras are added to test 5 one at a time: Stabilizer, Xenopavilia Style, the Smooth Embeddings, and then the elf's sampler, steps and CFG.

Each picture is measured with the grid check. Light, shading and detail are compared by eye, with the model names hidden.

**What it decides:**

- whether the text about PixMania has to change
- which settings we use for our own reference pictures
