"""Insert the standalone additions into guide-N.html. Usage: build_guide.py N L1 L2 ... Re-runnable: starts from the base copy."""
import json, re, subprocess, sys, importlib
sys.path.insert(0, "/home/claude/tools")

GUIDE = int(sys.argv[1]); LECTURES = [int(x) for x in sys.argv[2:]]
BASE = f"/home/claude/work/guide-{GUIDE}.base.html"
OUT = f"/home/claude/site/guide-{GUIDE}.html"
FIGS = "/home/claude/work/figs"
s = open(BASE).read()

# ---- math rendering ----
math_items = []
def collect(text):
    def rep(m):
        math_items.append(m.group(1)); return f"\x00M{len(math_items)-1}\x00"
    return re.sub(r"\$([^$]+)\$", rep, text)
def render_all(text):
    out = subprocess.run(["node", "/home/claude/tools/katex_render.js"], input=json.dumps([[t, False] for t in math_items]),
                         capture_output=True, text=True, cwd="/home/claude/tools", check=True).stdout
    htmls = json.loads(out)
    return re.sub(r"\x00M(\d+)\x00", lambda m: htmls[int(m.group(1))], text)

_seen = {}
def load_svg(name):
    svg = open(f"{FIGS}/{name}.svg").read()
    _seen[name] = _seen.get(name, 0) + 1
    tag = name if _seen[name] == 1 else f"{name}-{_seen[name]}"
    ids = set(re.findall(r'\sid="([^"]+)"', svg))
    for i in sorted(ids, key=len, reverse=True):
        svg = re.sub(rf'(\sid=")({re.escape(i)})(")', rf'\1{tag}-\2\3', svg)
        svg = svg.replace(f"url(#{i})", f"url(#{tag}-{i})").replace(f'href="#{i}"', f'href="#{tag}-{i}"')
    svg = svg.replace("*{stroke-linejoin: round; stroke-linecap: butt}", f"#{tag}-root *{{stroke-linejoin: round; stroke-linecap: butt}}")
    svg = svg.replace("<svg ", f'<svg id="{tag}-root" ', 1)
    return svg

def figure(name, caption):
    return (f'<figure class="fig">{load_svg(name)}'
            f'<figcaption><strong>Picture.</strong> {caption}</figcaption></figure>')

def words_box(entries):
    items = "".join(f"<dt>{t}</dt><dd>{d}</dd>" for t, d in entries)
    return f'<div class="words"><h4>Words you need</h4><dl>{items}</dl></div>'

def expand_figs(html):
    return re.sub(r"\{FIG:([^|]+)\|([^}]+)\}", lambda m: figure(m.group(1), collect(m.group(2))), html)

# ---- CSS ----
css_add = """
:root{--s1:#257de0;--s2:#f47230;--s3:#00b894}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--s1:#338ced;--s2:#e76624;--s3:#00a888}}
:root[data-theme="dark"]{--s1:#338ced;--s2:#e76624;--s3:#00a888}
.fig{margin:1.4rem 0 1.5rem}
.fig svg{width:100%;height:auto;display:block;max-width:46rem}
.fig svg text{font-family:var(--display)!important}
.fig figcaption{font-family:var(--display);font-size:.93rem;line-height:1.6;color:var(--muted);margin-top:.6rem;max-width:70ch}
.fig figcaption strong{color:var(--ink)}
.words,.orient{background:var(--paper);border:1px solid var(--rule);border-left:4px solid var(--accent);border-radius:6px;padding:.9rem 1.2rem;margin:1.3rem 0}
.words h4{margin:0 0 .3rem;font-family:var(--display);font-size:1rem;font-weight:600}
.words dl,.gloss dl{margin:0}
.words dt,.gloss dt{font-family:var(--display);font-weight:600;font-size:.97rem;margin-top:.65rem}
.words dd,.gloss dd{margin:.15rem 0 0 0;max-width:68ch}
.orient h2{margin-top:0;padding-top:0;border-top:0}
.note{font-family:var(--display);font-size:.93rem;color:var(--muted)}
.gloss dd .where{font-family:var(--display);font-size:.85rem;color:var(--muted)}
"""
anchor = "@media print{"
assert s.count(anchor) == 1
s = s.replace(anchor, css_add + anchor)

glossary = {}
def add_gloss(term, defn, where):
    key = re.sub(r"[^a-z0-9 ]", "", re.sub(r"\$[^$]*\$", "", term).lower()).strip()
    if key in glossary:
        if where not in glossary[key][2]: glossary[key][2].append(where)
    else:
        glossary[key] = [term, defn, [where]]

for L in LECTURES:
    mod = importlib.import_module(f"content_l{L}")
    head = f'<section class="view" id="pass1-l{L}"><h1>Pass 1 · Lecture {L}</h1>'
    assert s.count(head) == 1, head
    s = s.replace(head, head + collect(expand_figs(mod.OPENER)))
    for cid, c in mod.CARDS.items():
        i = s.index(f'<article class="card" id="{cid}">')
        j = s.index("</article>", i)
        card = s[i:j]
        lead = "<strong>Idea in plain words.</strong>" if "<strong>Idea in plain words.</strong>" in card else "<strong>Question it answers.</strong>"
        idea_end = card.index("</p>", card.index(lead)) + 4
        figs = "".join(figure(n, collect(cap)) for n, cap in c["figs"])
        w = words_box([(collect(t), collect(d)) for t, d in c["words"]])
        if "<p><strong>Needs first.</strong>" in card:
            needs = card.index("<p><strong>Needs first.</strong>")
            card = card[:idea_end] + figs + card[idea_end:needs] + w + card[needs:]
        else:
            card = card[:idea_end] + figs + w + card[idea_end:]
        s = s[:i] + card + s[j:]
        tag = cid.replace("card-", "").replace("-", ".")
        for t, d in c["words"]:
            if t in ("Constants", "Systems reading"): continue
            add_gloss(t, d, tag)
    for t, d, w in mod.OPENER_TERMS:
        add_gloss(t, d, w)

entries = sorted(glossary.values(), key=lambda e: re.sub(r"[^a-z0-9 ]", "", re.sub(r"\$[^$]*\$", "", e[0]).lower()).strip())
gl = ('<section class="view" id="glossary"><h1>Glossary</h1>'
      f'<p>Every term defined in the “Words you need” boxes of Lectures {LECTURES[0]} to {LECTURES[-1]}, alphabetically, with the cards where it is used ({len(entries)} terms).{" Terms from earlier lectures are in the earlier guides’ glossaries." if GUIDE > 1 else ""}</p><div class="gloss"><dl>'
      + "".join(f'<dt>{collect(t)}</dt><dd>{collect(d)} <span class="where">({", ".join(w)})</span></dd>' for t, d, w in entries)
      + "</dl></div></section>")
first = f'<section class="view" id="pass1-l{LECTURES[0]}">'
assert s.count(first) == 1
s = s.replace(first, gl + first, 1)
nav_start = '<a href="#start" data-view="start">Start here</a>'
assert s.count(nav_start) == 1
s = s.replace(nav_start, nav_start + '<a href="#glossary" data-view="glossary">Glossary</a>')
js = re.findall(r"/\^\(start\|[^/]*\)\$/", s)
assert len(js) == 1, js
s = s.replace(js[0], js[0].replace("(start|", "(start|glossary|"))

START_NOTE = r"""<p class="note"><strong>Reading without the slides.</strong> Every Pass 1 tab opens with “Before you start”: where the lecture fits in the course, what it does, and what you need to know first. Every card has at least one picture, computed from the models rather than copied from the slides, and a “Words you need” box. All the terms are collected in the Glossary tab. Read a tab top to bottom: opener, then each card's question, idea, picture and words, then its derivation.</p>"""
h2 = '<h2>How to use it</h2>'
assert s.count(h2) == 1
s = s.replace(h2, h2 + START_NOTE)

s = render_all(s)
assert "\x00" not in s and "{FIG" not in s
open(OUT, "w").write(s)
print("ok", len(s), "math", len(math_items), "glossary", len(entries))
