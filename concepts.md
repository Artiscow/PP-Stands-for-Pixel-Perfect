# Concept table

Where each important concept of "PP Stands for Pixel Perfect" is first used, where it is properly explained, where it is explained again, and what a reader has to know before it. Made on 2026-12-27 from a full reading of the document.

How to read it: sections are given by number and title, with the numbering of the document. "Tooltip" says whether the term has a hover definition in the glossary. "Brief" means a clause or a sentence, enough to read on with.

| Concept | First used in | Explained in | Explained again in | Needs to be known first | Tooltip |
|---|---|---|---|---|---|
| Latent (the small version of the picture) | Status board in 1.0 ("Latent vs pixel route") | 1.1 Latent space ("The picture", notes per cell, demo 1.1) | 1.2 Paradigm, Model, VAE (Axis 1, brief); 2.4 (work stage); 2.6 The compression ladder (cells, ratio, channels); 4.1 Anatomy of the model | Pixels as numbers | yes (latent, latent space, latent cell) |
| Latent space (all values the numbers can take; one for the picture, one for the prompt) | 1.1 Latent space | 1.1 (opening paragraph) | 1.8 (the board in demo 1.4); 5.3 Two detailed actors ("blend in latent space", in use only) | Latent | yes (covers both spaces) |
| VAE | Status board in 1.0 | 1.1 (note-taker and painter, then named) | 2.4 (paint-out); 2.6 (ratio); 4.1 (component card); 4.2 The VAE decision (blur, three options) | Latent | yes |
| Encoder and decoder (of the VAE) | 1.1 | 1.1 ("the note-taker is the encoder, the painter is the decoder") | 2.4 ("VAE decoder"); 4.1 (training and inference flows) | Latent | yes |
| Latent cell | 1.1 ("cells") | 1.1; 2.6 The compression ladder | 2.6 demo 2.2 "squeeze the latent"; 4.2 (grid maths) | Latent | yes |
| Compression ratio | 1.2 ("8× VAE", unexplained) | 2.6 The compression ladder | 3.1 The compression test; 4.2 The VAE decision | Latent cell | yes |
| Channels (numbers per cell) | 1.1 (as "the length of the notes", slider of demo 1.1) | 2.6 ("Two numbers the ratio leaves out") | 3.1 (controls) | Latent cell | yes |
| Patch size, patchify | 2.6 ("Two numbers the ratio leaves out") | 2.6 | 4.2 (brief); 4.3 The backbone ("Patchify size") | Latent cell, token | yes |
| Text encoder | 1.0 opening ("The prompt is read by a text encoder") | 1.1 ("The prompt") | 1.7; 1.8 (demo 1.4); 1.9 How words steer the picture; 4.1; 4.4 The encoder must speak prose | Nothing | yes |
| Vector, embedding | 1.1 | 1.1 ("a list of numbers, called a vector or an embedding") | 1.8 (the bars in demo 1.4); 1.9 ("a list of vectors", in use); 1.10 The pipeline, step 3 (caching) | Text encoder | embeddings, embedding space: yes; vector: yes |
| Embedding space | 1.1 | 1.1 ("Technically" box: the prompt's space) | 1.8 (the map of words in demo 1.4); 1.9 ("Why the encoder locks at training time", as "vector language") | Vector | yes |
| Diffusion | Status board in 1.0 | 1.2 Paradigm, Model, VAE (two sentences); 1.4 Decode paradigm (opening, and demo 1.2 "noise to picture") | 1.8 "From the prompt to the picture"; 2.0 (the reasons for the lean); 4.1 (inference flow, demo 4.1) | Noise, step | yes |
| Noise | 1.2 | 1.4 (demo 1.2) | 1.8 ("random notes, which the decoder would paint as noise"); 4.1 | Nothing | yes |
| Step | 1.2 ("step by step") | 1.4 (above demo 1.2: "a slice of it is removed") | 1.8 (demo 1.4: "From the start to the last step"); 1.10 (demo 1.6 "fewer steps"); 4.1 (demo 4.1: the backbone runs eight times) | Diffusion | step count: yes |
| Denoiser | 1.8 | 1.8 ("The part that decides the changes is the denoiser, which most of this document calls the backbone") | 4.1 (backbone card: "The denoiser") | Latent, step | yes |
| Backbone | 1.0 | 4.1 Anatomy of the model ("The denoiser. Turns noise into an image, steered by the text vectors") | 1.8 (brief, as another name for the denoiser); 4.3 The backbone (sizing) | Diffusion | yes |
| DiT, UNet | 1.2 ("efficient DiT"); 1.4 | 4.3 The backbone (sizes and the parameter rule; what a DiT is stays in the tooltip) | 2.6 (work row, in use); 4.2 (cost crossover) | Backbone, attention | yes |
| Seed | 1.8 | 1.8 ("What the random start decides") | 3.2 (harness, in use) | Noise | yes |
| Autoregressive (AR) | Status board in 1.0 | 1.2 (two sentences); 1.4 (opening, and demo 1.3 "one pixel at a time") | 2.0 Two roads to small (the cost at 300 art-pixels) | Token (loosely) | yes |
| Token | 1.2 ("pixel/token") | Tooltip only; 1.4 shows it in use ("each token IS a palette index") | 2.6 (patch size: "reads as one token"); 4.2 | Nothing | yes |
| Attention (self, cross) | 1.8 (its last paragraph) | 1.9 ("Attention, in plain terms", demo 1.5) | 2.6 and 4.2 (its cost grows with the square of the count); 5.3 Two detailed actors (bounded attention) | Vector | yes |
| CFG | 1.9 | 1.9 (one sentence after demo 1.5) | 5.1 (in use) | Diffusion, training | yes |
| Paradigm, model, finetune (three levels) | 1.2 | 1.2 | 2.0 Two roads to small ("The thesis"); 2.3 Build our own, small | Nothing | fine-tuning: yes |
| Parameters, weights | 1.2 (weights); 1.5 ("params") | 1.10 The pipeline ("What train actually means", weights); 4.3 (parameter rule of thumb) | 2.4 ("a separate dial") | Nothing | yes |
| Training (loss, gradient descent) | 1.0 ("A model learns from images paired with descriptions") | 1.10 The pipeline ("What 'train' actually means") | 1.1 and 1.8 ("practise"); 1.4 (training of diffusion, brief); 4.1 (training flow); 4.6 The training curriculum | Weights | yes |
| Flow matching, rectified flow, velocity | 1.4 | 1.4 (one sentence); 4.3 ("Flow matching scheduler") | 1.8 (note under demo 1.4); 1.10 (rectified flow, with demo 1.6); 4.1 (scheduler card, "velocity") | Diffusion, training | yes |
| Scheduler, sampler | 1.4 ("Samplers") | 4.1 (scheduler card) | 1.10 ("the scheduler choice"); 5.1 | Step | yes |
| Distillation | 1.4 (lean under diffusion) | 1.10 The pipeline (step 6 and demo 1.6) | 2.2 (SD-Turbo); 5.2 The quality playbook (the trap) | Step, training | yes |
| Quantisation (INT8, INT4, PTQ, QAT) | 1.0 ("a compressed (quantised) version") | 1.10 ("Step 6's other lever") | 4.5 Where every megabyte goes (fp16 and int4 columns); 5.2 | Weights | yes |
| LoRA, img2img, ControlNet | 2.0 Two roads to small | Tooltips only | 2.0 (as tools that assume diffusion) | Finetune | yes |
| Latent route, pixel route | Status board in 1.0 | 2.1 The two open routes | 1.1 ("What this means for our model", brief); 2.4; 4.2 ("Lean to challenge") | Latent, VAE | yes |
| Work stage, paint-out | 2.4 Where smallness comes from | 2.4 | 4.1 (demo 4.1: "paint-out · runs once") | Latent, VAE | yes |
| Effective grid, art-pixel, true grid | 1.6 Resolution & palette ("art-pixels per side") | 2.5 How much is really there (demo 2.1) | 4.2 ("the canvas is the effective grid") | Nothing | effective grid: yes; art-pixel: yes |
| Grid-snap, palette quantisation | 1.4 ("palette-snap pass") | 1.10 (step 2); 2.8 Data factory, up close (demo 2.3) | 5.2 (crispness pipeline) | Art-pixel | palette-snap, k-means: yes |
| Dithering | 1.6 ("dithered gradients") | 2.8 (demo 2.4) | none | Palette | yes |
| Super-resolution (SR), nearest-neighbour | 2.1 ("2× pixel-SR ladder") | 2.7 What we are not doing | 4.5 (budget row); 4.6 (stage 5) | Nothing | yes |
| Teacher, converter, data factory | 1.10 (step 1) | 2.8 Data factory, up close | 2.8 ("Breaking the teacher ceiling") | Training | yes |
| Caption, VLM, caching of embeddings | 1.1 (captions, with CLIP) | 1.10 (step 3); 2.8 (stages 7 and 8) | 1.9 ("Why the encoder locks"); 4.6 (stage 3) | Text encoder, vector | yes |
| PSNR, LPIPS, KID, FID, CLIP score, 2-AFC | 1.10 (step 5: FID, CLIP score) | 2.5 (PSNR, in the text); 3.1 The compression test (the table; the rest by tooltip) | 5.4 Measuring "good" | Nothing | yes |
| Attribute binding, bounded attention | 5.3 Two detailed actors | 5.3 | none | Cross-attention | attribute binding: yes; bounded attention: no |
| PoC, bake-off, harness | Status board in 1.0 | 4.7 The first model (PoC); 4.4 (bake-off); 3.2 The benchmark engine (harness) | 3.3 Results land here | Nothing | yes |

Demos by number: 1.1 one note per cell (1.1 Latent space); 1.2 noise to picture and 1.3 one pixel at a time (1.4 Decode paradigm); 1.4 a model that makes faces (1.8 A whole model in miniature); 1.5 point at the prompt (1.9 How words steer the picture); 1.6 why fewer steps can work (1.10 The pipeline); 2.1 run the measurement (2.5); 2.2 squeeze the latent (2.6); 2.3 stages 3 and 4, and 2.4 dithering (2.8); 4.1 press generate (4.1).
