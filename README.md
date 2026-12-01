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

## Standalone additions

Every Pass 1 tab of every guide was extended so it can be read without the slides: a "Before you start" opener, a figure and a "Words you need" box on every card, and a Glossary tab. The figures are simulated from the models (book constants), not copied from the slides. `build/` holds the scripts: `figlib.py` and `diaglib.py` (shared plotting and diagram helpers), `figs_lN.py` (plots), `diagrams_lN.py` (hand-drawn diagrams), `content_lN.py` (text), `tem.py` (encoder and decoder toolkit for guides 2 to 4), `build_guide.py N lectures...` (inserts everything into guide N). It starts from the pre-addition guide, which is the guide at commit 0ebf1be; paths inside the scripts point at the original build workspace and need adjusting to re-run.
