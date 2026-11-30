# BMEB W4020 study guides

Live site: https://pu9ak.github.io/comp-neuro/

| File | Covers |
|---|---|
| `index.html` | Start page linking the four guides |
| `guide-1.html` | Lectures 2–5: Hodgkin-Huxley, memristors, I/O equivalence, PRC/PIF, synapses |
| `guide-2.html` | Lectures 6–7: time encoding and decoding, geometry, feedback |
| `guide-3.html` | Lectures 8–9: audio and video TEMs |
| `guide-4.html` | Lectures 10–11: channel identification machines |
| `RULEBOOK.md` | How each guide is built and checked (v2) |

Each guide is one self-contained HTML file (styles, scripts and figures inline), so editing means editing that one file.

## Editing remotely

- **Small change:** open the file on github.com, press `.` to open github.dev (a VS Code editor in the browser), find the text with Ctrl/Cmd+F, edit, and commit. The guides are 1–3 MB, too big for GitHub's basic pencil editor.
- **Bigger change:** clone, edit locally, push.

GitHub Pages republishes about a minute after each push to `main`.

## Standalone additions (guide 1)

The Lecture 2 tab of `guide-1.html` was extended so it can be read without the slides: a "where this fits" opener, a figure and a "Words you need" box on every card, and a Glossary tab. The figures are simulated from the models (book chapter 2 constants), not copied from the slides. `build/` holds the scripts that made them: `figs_l2.py` (plots), `diagrams_l2.py` (hand-drawn diagrams), `content_l2.py` (text), `build_g1.py` (inserts everything into the guide). `build_g1.py` starts from the pre-addition guide, which is `guide-1.html` at commit 0ebf1be; paths inside the scripts point at the original build workspace and need adjusting to re-run.
