"""Insert the standalone additions into guide-1.html. Re-runnable: always starts from the base copy."""
import json, re, subprocess, sys, html as H
sys.path.insert(0, "/home/claude/tools")
from content_l2 import OPENER, CARDS, OPENER_TERMS, START_NOTE

BASE = "/home/claude/work/guide-1.base.html"
OUT = "/home/claude/site/guide-1.html"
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

def load_svg(name):
    svg = open(f"{FIGS}/{name}.svg").read()
    ids = set(re.findall(r'\sid="([^"]+)"', svg))
    for i in sorted(ids, key=len, reverse=True):
        svg = re.sub(rf'(\sid=")({re.escape(i)})(")', rf'\1{name}-\2\3', svg)
        svg = svg.replace(f"url(#{i})", f"url(#{name}-{i})").replace(f'href="#{i}"', f'href="#{name}-{i}"')
    # matplotlib's global '*' rule would leak into the page; scope it to this svg
    svg = svg.replace("*{stroke-linejoin: round; stroke-linecap: butt}", f"#{name}-root *{{stroke-linejoin: round; stroke-linecap: butt}}")
    svg = svg.replace("<svg ", f'<svg id="{name}-root" ', 1)
    return svg

def figure(name, caption):
    return (f'<figure class="fig">{load_svg(name)}'
            f'<figcaption><strong>Picture.</strong> {caption}</figcaption></figure>')

def words_box(entries):
    items = "".join(f"<dt>{t}</dt><dd>{d}</dd>" for t, d in entries)
    return f'<div class="words"><h4>Words you need</h4><dl>{items}</dl></div>'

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

# ---- opener ----
l2_head = '<section class="view" id="pass1-l2"><h1>Pass 1 · Lecture 2</h1>'
assert s.count(l2_head) == 1
op = re.sub(r"\{FIG:([^|]+)\|([^}]+)\}", lambda m: figure(m.group(1), collect(m.group(2))), OPENER)
s = s.replace(l2_head, l2_head + collect(op))

# ---- cards ----
for cid, c in CARDS.items():
    i = s.index(f'<article class="card" id="{cid}">')
    j = s.index("</article>", i)
    card = s[i:j]
    lead = "<strong>Idea in plain words.</strong>" if "<strong>Idea in plain words.</strong>" in card else "<strong>Question it answers.</strong>"
    idea_end = card.index("</p>", card.index(lead)) + 4
    figs = "".join(figure(n, collect(cap)) for n, cap in c["figs"])
    w = words_box([(collect(t), collect(d)) for t, d in c["words"]])
    if "<p><strong>Needs first.</strong>" in card:
        needs = card.index("<p><strong>Needs first.</strong>")
        assert idea_end <= needs
        card = card[:idea_end] + figs + card[idea_end:needs] + w + card[needs:]
    else:
        card = card[:idea_end] + figs + w + card[idea_end:]
    print(cid, "lead:", lead[8:26], "| needs-first:", "<p><strong>Needs first.</strong>" in s[i:j])
    s = s[:i] + card + s[j:]

# ---- glossary ----
entries = []
for cid, c in CARDS.items():
    tag = cid.replace("card-", "").replace("-", ".")
    for t, d in c["words"]:
        if t in ("Constants", "Systems reading"): continue
        entries.append((t, d, tag))
entries += OPENER_TERMS
def sortkey(e): return re.sub(r"[^a-z ]", "", re.sub(r"\$[^$]*\$", "", e[0]).lower()).strip()
entries.sort(key=sortkey)
gl = ('<section class="view" id="glossary"><h1>Glossary</h1>'
      '<p>Every term defined in the Lecture 2 cards, alphabetically, with the card where it is used. '
      'Lecture 3–5 terms will be added when those tabs get the same treatment.</p><div class="gloss"><dl>'
      + "".join(f'<dt>{collect(t)}</dt><dd>{collect(d)} <span class="where">({w})</span></dd>' for t, d, w in entries)
      + "</dl></div></section>")
s = s.replace('<section class="view" id="pass1-l2">', gl + '<section class="view" id="pass1-l2">', 1)
nav_start = '<a href="#start" data-view="start">Start here</a>'
assert s.count(nav_start) == 1
s = s.replace(nav_start, nav_start + '<a href="#glossary" data-view="glossary">Glossary</a>')
js = "/^(start|pass1-l[2345]|pass2|verification|rulebook)$/"
assert s.count(js) == 1
s = s.replace(js, "/^(start|glossary|pass1-l[2345]|pass2|verification|rulebook)$/")

# ---- Start tab note ----
h2 = '<h2>How to use it</h2>'
assert s.count(h2) == 1
s = s.replace(h2, h2 + START_NOTE)

s = render_all(s)
assert "\x00" not in s and "{FIG" not in s
open(OUT, "w").write(s)
print("ok", len(s), "math", len(math_items))
