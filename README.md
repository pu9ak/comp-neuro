# BMEB W4020 study guides

Live site: https://pu9ak.github.io/comp-neuro/

| File | Covers |
|---|---|
| `index.html` | Start page linking the guides and the practice sheet |
| `guide-1.html` | Lectures 2–5: Hodgkin-Huxley, memristors, I/O equivalence, PRC/PIF, synapses |
| `guide-2.html` | Lectures 6–7: time encoding and decoding, geometry, feedback |
| `guide-3.html` | Lectures 8–9: audio and video TEMs |
| `guide-4.html` | Lectures 10–11: channel identification machines |
| `guide-5.html` | Lectures 12–13: multidimensional receptive fields, iPRC identification, noisy CIMs and Tikhonov |
| `practice.html` | Final-exam practice: crib-sheet reading, mock final, short and long questions, homework map |
| `RULEBOOK.md` | How each guide is built and checked (v2) |

Each guide is one self-contained HTML file (styles, scripts and figures inline), so editing means editing that one file.

## Editing remotely

- **Small change:** open the file on github.com, press `.` to open github.dev (a VS Code editor in the browser), find the text with Ctrl/Cmd+F, edit, and commit. The guides are 1–3 MB, too big for GitHub's basic pencil editor.
- **Bigger change:** clone, edit locally, push.

GitHub Pages republishes about a minute after each push to `main`.

## Standalone additions

Every Pass 1 tab of every guide was extended so it can be read without the slides: a "Before you start" opener, a figure and a "Words you need" box on every card, and a Glossary tab. The figures are simulated from the models (book constants), not copied from the slides. `build/` holds the scripts: `figlib.py` and `diaglib.py` (shared plotting and diagram helpers), `figs_lN.py` (plots), `diagrams_lN.py` (hand-drawn diagrams), `content_lN.py` (text), `tem.py` (encoder and decoder toolkit for guides 2 to 4), `build_guide.py N lectures...` (inserts everything into guide N). It starts from the pre-addition guide, which is the guide at commit 0ebf1be; paths inside the scripts point at the original build workspace and need adjusting to re-run.

## Guide 5 and the practice sheet

Built differently from guides 1–4: they are generated whole, not inserted into a base copy, and the scripts use paths relative to the repo.

- `build/g5_common.py`: trigonometric spaces, integrate-and-fire simulators with feedback, Hodgkin-Huxley; `build/g5_fig.py`: figure helpers.
- `build/verify_g5.py`: 32 checks; `build/verify_g5_video.py`: 3 checks on a video (x, y, t) receptive field; `build/verify_g5_bsg.py`: 3 checks on receptive fields in front of a Hodgkin-Huxley neuron with conditional iPRCs (about 70 s). All write to `build/_out/`; `build/figs_g5.py`: the figures.
- `build/content_g5.py`, `build/content_practice.py`: all text; `build/build_g5.py`: assembles `guide-5.html` and `practice.html`, reusing guide 4's head, rulebook tab and script.

```
cd build
python3 verify_g5.py > _out/verify_g5_output.txt
python3 verify_g5_video.py > _out/verify_g5_video_output.txt
python3 verify_g5_bsg.py > _out/verify_g5_bsg_output.txt
python3 figs_g5.py
NODE_PATH=/path/to/node_modules python3 build_g5.py   # needs katex 0.16.47
```

NumPy, SciPy, SymPy and Matplotlib are needed; `build/_out/` is not committed.

## December additions to guides 1 and 2

Material from the course's interactive textbook (repository BMEBW4020-2026) and book chapters 4 and 6 that the guides lacked: card L6.8 (threshold-insensitive decoding, book §6.6), conditional iPRCs in card L6.5, the Lebesgue amplitude sampler in card L6.7, and the iPRC's dependence on the bias current in guide 1's card L4.6.

```
cd build
python3 verify_additions.py > _out/verify_additions_output.txt   # 18 checks, a few minutes
python3 figs_additions.py
NODE_PATH=/path/to/node_modules python3 additions_g12.py          # starts from git HEAD's guide-1/2.html
```

Guide 4 gets the same treatment from the chapter 11 and 12 notebooks (error curves in card L10.6, the van der Pol example in L11.4, spike-train inputs in L11.6):

```
python3 verify_additions_g4.py > _out/verify_additions_g4_output.txt   # 9 checks, under a minute
python3 figs_additions_g4.py
NODE_PATH=/path/to/node_modules python3 additions_g4.py
```

`additions_g12.py` and `additions_g4.py` start from the committed guides, so run it once after a commit that does not yet contain the additions, or re-run it on a checkout of the previous commit. `htmltools.py` holds the shared KaTeX and figure helpers.

## Revise marks

Every Pass 1 card has a "☆ Revise" button. A marked card is highlighted and listed at the top of its lecture tab, on the guide's Start tab, with a count in the side navigation, and across all guides on `index.html`; each entry links to its card. Marks are kept in the browser's localStorage (key `w4020-revise`), so they persist on one browser and device, not across devices.

`build/revise_marks.py` injects the feature into every `guide-*.html` and `index.html`. It is re-runnable and does not depend on how a guide was built, so run it again after any script that regenerates a guide:

```
cd build && python3 revise_marks.py
```

## Final pass tabs

Guide 1 has a "Final pass · Lecture 4" tab (cards F4.1 to F4.6): Lecture 4 retold as one storyline with short derivations, for re-reading after Pass 1. Its cards carry `data-revise-default`, so they start marked to revise the first time a browser opens the guide; unmarking sticks. `revise_marks.py` treats `final-*` tabs like Pass 1 tabs.

```
cd build
NODE_PATH=/path/to/node_modules python3 final_pass_l4.py   # re-runnable
python3 revise_marks.py
```
