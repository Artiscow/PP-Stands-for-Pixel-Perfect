# AGENTS.md

Read this first. It says what this project is for, and that decides most questions about how to work on it.

**Never edit anything in this file without the author's explicit permission. To suggest a change, give the author a quality draft to accept or reject.**

## Closing what was opened

- **Always close processes when they are no longer in use**: browsers such as Brave and Firefox, local servers, and anything else started for a test. Check that they are really gone, because closing the window or the launcher can leave the browser running.
- Only close what the agent started. The author's own browser and programs stay open.

## Commits and pushes

- **No agent commits or pushes. The author does both.**
- When it is time to commit or push, the agent first checks that nothing is broken: the document opens and its demos work, saving from the editor works, and CodeQL (installed locally) finds no new problems in the code.
- A push also updates the website, so `python3 site.py` has to run without errors first.
- The agent then reports what was checked and what was found, and suggests a commit title. If something is broken, it says so first.
- Commit titles say what has been done, in the past tense, such as "Rewrote the README and updated the model comparison".
- `CHANGELOG.md` is only written when it is time to commit or push. Entries are short and say what changed.

## The purpose

This project is how its author learns to design, structure and train an image model. The learning is the point. The model is how it happens.

We are building a small model that draws detailed pixel art. A real project gives every idea a reason to be there: a VAE is not explained because it is on a list of topics, but because we have to decide whether our model needs one.

The document, `PP Stands for Pixel Perfect.html`, is where that learning is written down. Each part should do three things:

1. Explain an idea in plain words.
2. Let the reader try it.
3. Use it for a real choice in our model.

If the model falls short, but the author can explain why, the document has done its job.

## Who it is for

First the author, who started without knowing how image models work. The wish is that a stranger starting from zero can follow it just as well, so that is the test for every section: could they, using only what came before it on the page?

## The model

- Small, and able to run on modest hardware.
- General: characters, objects, backgrounds and whole scenes.
- In the detailed, painterly pixel style of the reference pictures, at sizes people actually use.
- Free and non-commercial.

The question that drives it: how small can it get and still look this good?

## What this means for the work

- **Understanding comes before text.** When a new concept is needed, talk it through with the author first and write it up once it makes sense to them. A finished section about something the author has not worked through defeats the purpose.
- **Propose, agree, then edit.** Suggest new material and wait for a yes. Make the change that was asked for and leave the rest alone.
- **The document is alive.** It is the author's exploration, in the author's voice. Open questions stay open, and estimates are marked as estimates until they are measured.
- **Changing our minds is part of the learning.** When a plan changes, keep the reason it changed. Remove places where the document contradicts itself without saying why, and remarks about the editing itself ("this section used to say").
- **Explain corrections.** The reason a number was wrong teaches more than the new number.
- **Be honest about what is known.** Give sources for facts, say what a demo simplifies, and never present a guess as a result.
- **Refer to sources.** When we have a source for something, always refer to it in some way, such as a numbered link in the text that leads to its entry in Chapter 7.
- **Training on the GPU comes much later.** Until the author brings it up, keep training runs as plans.
- **GB English.** Everything is written in British English: colour, neighbour, labelled.

It is not a specification, a pitch, a research paper or a finished textbook.

## Where things are

- `STYLE.md`: how the document is written, how its demos work, and how its editor is built. Read it before editing the document.
- "Where the project stands", near the top of the document: what is settled, leaning and open right now.
- `CHANGELOG.md`: what changed and why, including decisions.
- `README.md`: what the project is, and how to read the document.
- `EDITING.md`: how to edit the document.
- `FILES.md`: what each file is.
- `site.py` and `wrangler.jsonc`: the website. Cloudflare makes and publishes it after every push.

## Before touching files

- Edit only the document. `support.js` is generated.
- The last lines of the document are copies of the pictures, several megabytes long. Leave them alone, and limit searches so they are not printed.
- After adding or changing a picture by hand, run `python3 edit.py --pack`.
