"""Build guide-5.html and practice.html.

Usage:  NODE_PATH=/path/to/node_modules python3 build_g5.py
(needs katex 0.16.47 under NODE_PATH; run verify_g5.py, verify_g5_video.py, verify_g5_bsg.py and figs_g5.py first).
Reuses guide-4.html's head (fonts, KaTeX CSS, page CSS), rulebook tab and script.
"""
import html, json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
FIGS = os.path.join(HERE, "_out", "figs")
g4 = open(os.path.join(SITE, "guide-4.html")).read()

# ------------------------------------------------------------------ math
math_items = []


def collect(text):
    def rep_d(m):
        math_items.append((html.unescape(m.group(1)), True)); return f"\x00M{len(math_items)-1}\x00"
    def rep_i(m):
        math_items.append((html.unescape(m.group(1)), False)); return f"\x00M{len(math_items)-1}\x00"
    text = re.sub(r"\$\$(.+?)\$\$", rep_d, text, flags=re.S)
    return re.sub(r"\$([^$]+)\$", rep_i, text)


def render_all(text):
    r = subprocess.run(["node", os.path.join(HERE, "katex_render.js")], input=json.dumps(math_items),
                       capture_output=True, text=True, cwd=HERE)
    if r.returncode:
        chk = "const k=require('katex');const a=JSON.parse(require('fs').readFileSync(0,'utf8'));a.forEach(([t,d],i)=>{try{k.renderToString(t,{displayMode:d,throwOnError:true})}catch(e){console.log(i+' :: '+t.slice(0,160)+' :: '+e.message.slice(0,160))}})"
        print(subprocess.run(["node", "-e", chk], input=json.dumps(math_items), capture_output=True, text=True).stdout)
        raise SystemExit("KaTeX failed")
    out = r.stdout
    htmls = json.loads(out)
    return re.sub(r"\x00M(\d+)\x00", lambda m: htmls[int(m.group(1))], text)


# ------------------------------------------------------------------ figures
_seen = {}


def load_svg(name):
    svg = open(os.path.join(FIGS, f"{name}.svg")).read()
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
    return f'<figure class="fig">{load_svg(name)}<figcaption><strong>Picture.</strong> {caption}</figcaption></figure>'


def expand_figs(s):
    return re.sub(r"\{FIG:([^|]+)\|(.+?)\}(?=[ \t]*\n)", lambda m: figure(m.group(1), m.group(2)), s, flags=re.S)


def words_box(entries):
    return '<div class="words"><h4>Words you need</h4><dl>' + "".join(f"<dt>{t}</dt><dd>{d}</dd>" for t, d in entries) + "</dl></div>"


# ------------------------------------------------------------------ shared page parts
HEAD = g4[: g4.index("</head>")]
EXTRA_CSS = """
.q header .meta{margin-top:.2rem}
.q .prompt p{margin:.5rem 0}
.mark{font-family:var(--mono);font-size:.8rem;color:var(--muted)}
"""
HEAD = HEAD.replace("@media print{", EXTRA_CSS + "@media print{", 1)
RULEBOOK = g4[g4.index('<section class="view" id="rulebook">'): g4.index("</main>")]
SCRIPT = g4[g4.index("<script>"): g4.index("</script>") + 9]
START_NOTE = """<p class="note"><strong>Reading without the slides.</strong> Every Pass 1 tab opens with “Before you start”: where the lecture fits in the course, what it does, and what you need to know first. Every card has at least one picture, computed from the models rather than copied from the slides, and a “Words you need” box. All the terms are collected in the Glossary tab. Read a tab top to bottom: opener, then each card's question, idea, picture and words, then its derivation.</p>"""


def page(title, brand, nav, views, script):
    h = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", HEAD)
    navhtml = f'<nav aria-label="Sections"><p class="brand">BMEB W4020<br><span>{brand}</span></p>' + "".join(
        f'<a href="#{v}" data-view="{v}">{lab}</a>' for v, lab in nav) + '<a href="index.html" style="margin-top:auto">All guides</a></nav>'
    return h + "</head>\n<body>\n<div class=\"shell\">\n" + navhtml + "\n<main>" + views + "</main>\n</div>\n" + script + "\n</body>\n</html>\n"


# ------------------------------------------------------------------ guide 5
import content_g5 as C

glossary = {}


def add_gloss(term, defn, where):
    key = re.sub(r"[^a-z0-9 ]", "", re.sub(r"\$[^$]*\$", "", term).lower()).strip() or term
    if key in glossary:
        if where not in glossary[key][2]:
            glossary[key][2].append(where)
    else:
        glossary[key] = [term, defn, [where]]


def card_html(c):
    figs = "".join(figure(n, cap) for n, cap in c["figs"])
    return (f'<article class="card" id="card-{c["cid"].replace(".", "-")}"><header><span class="cid">{c["cid"]}</span><h3>{c["title"]}</h3>'
            f'<span class="chip {c["tag"].split()[0]}">{c["tag"]}</span><p class="meta">{c["meta"]}</p></header>'
            f'<p><strong>Question it answers.</strong> {c["question"]}</p>\n<p><strong>Idea in plain words.</strong> {c["idea"]}</p>'
            + figs + words_box(c["words"]) + "\n" + expand_figs(c["body"]) + "</article>\n")


sections = []
start = C.START.replace("{START_NOTE}", START_NOTE)
sections.append(f'<section class="view" id="start">{start}</section>\n')
pass1 = []
for L in C.LECTURES:
    s = f'<section class="view" id="pass1-l{L}"><h1>Pass 1 · Lecture {L}</h1>' + expand_figs(C.OPENER[L])
    for c in [c for c in C.CARDS if c["lec"] == L]:
        s += card_html(c)
        for t, d in c["words"]:
            add_gloss(t, d, c["cid"])
    if L == 13:
        s += C.REVIEW_MAP
    pass1.append(s + "</section>\n")
for t, d, w in C.OPENER_TERMS:
    add_gloss(t, d, w)
entries = sorted(glossary.values(), key=lambda e: re.sub(r"[^a-z0-9 ]", "", re.sub(r"\$[^$]*\$", "", e[0]).lower()).strip())
gl = ('<section class="view" id="glossary"><h1>Glossary</h1>'
      f'<p>Every term defined in the “Words you need” boxes of Lectures 12 to 13, alphabetically, with the cards where it is used ({len(entries)} terms). Terms from earlier lectures are in the earlier guides’ glossaries.</p><div class="gloss"><dl>'
      + "".join(f'<dt>{t}</dt><dd>{d} <span class="where">({", ".join(w)})</span></dd>' for t, d, w in entries) + "</dl></div></section>\n")
sections.append(gl)
sections += pass1
p2 = ('<section class="view" id="pass2"><h1>Pass 2 · Recall + prove</h1><div class="bar"><span id="count"></span><button type="button" id="clear">Clear ticks</button></div>'
      '<p>Blank page, slides closed. Write each answer before opening it; tick only what you produced cleanly.</p>\n')
for L in C.LECTURES:
    p2 += f"<h2>{C.PASS2_HEAD[L]}</h2>\n"
    for e in [e for e in C.PASS2 if e["lec"] == L]:
        qid = "q-" + e["cid"].replace(".", "-")
        p2 += (f'<article class="q" data-q="{qid}"><header><span class="cid">{e["cid"]}</span><span class="chip {e["tag"]}">{e["tag"]}</span>'
               f'<label class="tick"><input type="checkbox" id="{qid}"> recalled cleanly</label></header><div class="prompt">'
               + "".join(f"<p>{p}</p>\n" for p in e["prompts"]) + '</div><details><summary>Show answer</summary>'
               + "".join(f"<p>{a}</p>\n" for a in e["answers"]) + f'<p class="meta">Full version: Pass 1, card {e["cid"]}.</p></details></article>\n')
sections.append(p2 + "</section>\n")
out_txt = html.escape("\n".join(open(os.path.join(HERE, "_out", f)).read().rstrip() + "\n" for f in ("verify_g5_output.txt", "verify_g5_video_output.txt", "verify_g5_bsg_output.txt")))
code = "".join(f"<h2>Code: {f}</h2><pre>{html.escape(open(os.path.join(HERE, f)).read())}</pre>" for f in ("verify_g5.py", "verify_g5_video.py", "verify_g5_bsg.py", "g5_common.py"))
sections.append('<section class="view" id="verification"><h1>Verification</h1>' + C.VERIF_INTRO + f"<h2>Output</h2><pre>{out_txt}</pre>" + code + "</section>\n")
sections.append(RULEBOOK)

body = collect("".join(sections))
nav = [("start", "Start here"), ("glossary", "Glossary"), ("pass1-l12", "Pass 1 · Lecture 12"), ("pass1-l13", "Pass 1 · Lecture 13"),
       ("pass2", "Pass 2 · Recall + prove"), ("verification", "Verification"), ("rulebook", "Rulebook")]
script = SCRIPT.replace("pass1-l1[01]", "pass1-l1[23]").replace("w4020-l10-11-ticks", C.KEY)
assert "pass1-l1[23]" in script and C.KEY in script
g5 = page(C.TITLE, C.BRAND, nav, body, script)

# ------------------------------------------------------------------ practice sheet
import content_practice as P

pviews = {"start": P.START, "crib": P.CRIB, "howto": P.HOWTO, "mock": P.MOCK, "short": P.SHORT, "long": P.LONG, "hwmap": P.HWMAP}
bar = '<div class="bar"><span class="count"></span><button type="button" class="clear">Clear ticks</button></div>'
pb = ""
for v, lab in P.VIEWS:
    content = expand_figs(pviews[v])
    if v in ("mock", "short", "long"):
        content = content.replace("</h1>", "</h1>" + bar, 1)
    pb += f'<section class="view" id="{v}">{content}</section>\n'
pbody = collect(pb)
ids = "|".join(v for v, _ in P.VIEWS)
pscript = """<script>(function () {
  var views = [].slice.call(document.querySelectorAll('.view'));
  var links = [].slice.call(document.querySelectorAll('nav a[data-view]'));
  function show() {
    var id = (location.hash || '#start').slice(1);
    if (!document.getElementById(id) || !/^(%s)$/.test(id)) id = 'start';
    views.forEach(function (v) { v.classList.toggle('on', v.id === id); });
    links.forEach(function (a) { a.classList.toggle('on', a.dataset.view === id); });
    window.scrollTo(0, 0);
  }
  window.addEventListener('hashchange', show);
  show();
  var KEY = '%s';
  var state = {};
  try { state = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { state = {}; }
  var boxes = [].slice.call(document.querySelectorAll('.q input[type=checkbox]'));
  function save() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} }
  function paint() {
    var n = 0;
    boxes.forEach(function (b) { b.checked = !!state[b.id]; b.closest('.q').classList.toggle('done', b.checked); if (b.checked) n++; });
    [].forEach.call(document.querySelectorAll('.count'), function (c) { c.textContent = n + ' of ' + boxes.length + ' questions answered cleanly'; });
  }
  boxes.forEach(function (b) { b.addEventListener('change', function () { state[b.id] = b.checked; save(); paint(); }); });
  [].forEach.call(document.querySelectorAll('.clear'), function (btn) { btn.addEventListener('click', function () {
    state = {}; save(); paint();
    [].forEach.call(document.querySelectorAll('.q details'), function (d) { d.open = false; });
  }); });
  paint();
})();
</script>""" % (ids, P.KEY)

# render all math of both pages in one node call
g5 = render_all(g5)
pr = page(P.TITLE, P.BRAND, P.VIEWS, render_all(pbody), pscript)
for s_, n_ in ((g5, "guide-5.html"), (pr, "practice.html")):
    assert "\x00" not in s_ and "{FIG" not in s_ and "{START_NOTE}" not in s_, n_
    open(os.path.join(SITE, n_), "w").write(s_)
    print(n_, len(s_))
print("math items", len(math_items), "glossary", len(entries))
