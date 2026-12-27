# PP Stands for Pixel Perfect

How does an image model work, and what does it take to design, build and train one? This project is a way for me to learn that, by building a small model that draws detailed pixel art.

The project is called PP Stands for Pixel Perfect, or PP for short. Pixel Perfect is also the name of an existing pixel art model, which is the quality bar here. PP is a separate project and is not connected to that model or its makers.

**Read it on the website: [pp.artiscow.workers.dev](https://pp.artiscow.workers.dev)**

The learning is written down in one long page, `PP Stands for Pixel Perfect.html`. It aims to explain how image models work, starting from zero, with demos to try along the way, and uses each idea to make a real choice for the model. The project is at the planning stage: training comes later, and numbers that are not measured yet are marked as estimates.

## The idea

The hypothesis: a model that only makes pixel art has far less to learn than one that makes every kind of image, so it can be a fraction of the size and still make pictures that look good and are full of detail. The question behind the project is how small it can get.

![Two comparisons. First the same picture twice, an instant photo of a fox and a hedgehog in tweed suits: as an ordinary image with 2,359,296 pixels and 438,223 colours, and as pixel art with 65,536 pixels and 64 colours. Then the sizes of seven models in 8-bit, with the image model first and the text encoder second. Krea 2 Turbo: 13.7GB and 4.7GB. Z-Image Turbo: 7.2GB and 4.3GB. MOSS-Image: 5.5GB and 9.5GB. SDXL: 3.1GB and 0.9GB. Anima, for anime and illustration: 2.2GB and 0.6GB. Stable Diffusion 1.5: 1.5GB and 0.1GB. All but Anima draw every kind of image. This project, only for pixel art and an estimate: up to 0.12GB, with a text encoder that is still to be chosen.](assets/readme.png)

The pixel art version is the ordinary image put on a grid of 256×256 pixels, with a palette of 64 colours.

The bars show the image model, the part that draws, and beside it the text encoder, the part that reads the prompt. The hypothesis is about the image model.

What a model draws is one of several things that decide its size. Stable Diffusion 1.5, from 2022, draws every kind of image and is the smallest of the published models here. SDXL followed in 2023 with a larger image model and [much better pictures](https://arxiv.org/abs/2307.01952). A size therefore only means something together with how good the pictures look.

Anima is about the same size as [Cosmos-Predict2](https://huggingface.co/nvidia/Cosmos-Predict2-2B-Text2Image), the model it was built on. It shows how good a model of that size can look when it keeps to one kind of art. [RD Flow 64](https://huggingface.co/Retro-Diffusion/rd-flow-64) and [LiliPixel-V1](https://huggingface.co/Pinkstack/LiliPixel-V1-190M) were built from scratch for pixel art and are about a tenth of Anima's size, but both stop at 64×64 pixels. Whether a model that small can hold a detailed picture is what this project sets out to learn.

Our own bar is an estimate: up to 120 million parameters, the numbers a model learns, which is 0.12GB in 8-bit. Chapter 4 of the document shows where the 120 million comes from. The text encoder is still to be chosen, and its size matters: a large one would outweigh the image model many times over.

The model we are aiming for:

- Small, and able to run on modest hardware.
- General: characters, objects, backgrounds and whole scenes.
- In a detailed, painterly pixel style, at sizes large enough to hold fine detail.
- Free and non-commercial.

### Where the sizes come from

The sizes are in 8-bit, a compressed form that is common for running the newer models at home. They are read from the files, and other 8-bit versions can differ. Stable Diffusion 1.5 shrinks little in 8-bit, because most of it stays in 16-bit in that file. SDXL and Stable Diffusion 1.5 are often shared as 16-bit files of 6.9GB and 2.1GB, with everything inside.

- **Image models:** [Krea 2 Turbo](https://huggingface.co/vantagewithai/Krea-2-Turbo-GGUF), [Z-Image Turbo](https://huggingface.co/unsloth/Z-Image-Turbo-GGUF), [MOSS-Image](https://huggingface.co/unsloth/MOSS-Image-SFT-GGUF), [Anima](https://huggingface.co/Abiray/Anima-base-v1.0-GGUF).
- **Image models with their text encoders:** [SDXL](https://huggingface.co/genai-archive/stable-diffusion-xl-base-1.0-gguf), [Stable Diffusion 1.5](https://huggingface.co/second-state/stable-diffusion-v1-5-GGUF).
- **Text encoders:** [Qwen3-VL 4B](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct-GGUF), [Qwen3 4B](https://huggingface.co/Qwen/Qwen3-4B-GGUF), [Qwen3.5 9B](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF), [Qwen3 0.6B](https://huggingface.co/Qwen/Qwen3-0.6B-GGUF).

## Who it is for

First for me, as I learn. The wish is that a stranger starting from zero can follow it too, whether technical or not, so each idea is explained in plain words before it is used.

It is a living exploration: everything is work in progress, and plans change as I learn more. "Where the project stands", near the top of the document, lists what is settled, leaning and open right now.

## What is in the document

1. **Initial exploration.** The core ideas (latent space, diffusion and autoregression, attention), the four big decisions, and how the parts fit together.
2. **Direction.** What is settled, the two open routes to a small model, how much detail the reference pictures really hold, and how the training pictures will be made.
3. **Validate.** The measurements that will replace the estimates. The results are still pending.
4. **The build.** The plan for each part of the model, where every megabyte goes, and the first small proof of concept.
5. **Maximise quality.** Where quality comes from in a small model, and how "good" will be measured.
6. **Prior art.** Who has done something similar, and where they stopped.
7. **References.** The papers and pages behind the claims.

The blocks marked TRY IT are demos that run in the browser. Each one says what it simplifies.

## Reading it locally

1. Download the project (the green **Code** button, then **Download ZIP**) and unpack it, or clone it with git.
2. Open `PP Stands for Pixel Perfect.html` in a browser, for example with a double click.

That one file is enough. It holds its own copies of the pictures and of the code the page runs on, which is why it is about 7 MB. It needs an internet connection, for the fonts and for React, the library the page runs on.

Tested in Brave and in Mullvad Browser. Mullvad scrambles what a page reads from pictures, a privacy feature, so the demos that work on pictures stay empty there and a bar at the top says why.

## More

- [EDITING.md](EDITING.md): how to edit the document.
- [FILES.md](FILES.md): what each file in the project is.

## Licence

- **The text and the project's own pictures** are by Artiscow and may be shared and changed for non-commercial use under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.en), with credit and under the same licence. The full text is in [LICENSE](LICENSE).
- **The code** is under the MIT licence, in [LICENSE-CODE](LICENSE-CODE). That is `edit.py`, `site.py`, the scripts in `benchmark/` and the scripts inside the document.
- **Not covered:** the `ref-` pictures and their versions in `assets/snapped/`, which belong to the people who made them, and `support.js`, which comes from Claude Design. The makers are named in [FILES.md](FILES.md).
