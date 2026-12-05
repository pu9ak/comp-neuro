"""Small helpers shared by the page builders: KaTeX rendering of $...$ / $$...$$, inline SVG figures,
"Words you need" boxes. KaTeX 0.16.47 must be resolvable by node (set NODE_PATH)."""
import html, json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.join(HERE, "_out", "figs")


class Math:
    """Collect math from HTML fragments, render it all in one node call, substitute back."""

    def __init__(self):
        self.items = []

    def collect(self, text):
        def rep(disp):
            def f(m):
                self.items.append((html.unescape(m.group(1)), disp))
                return f"\x00M{len(self.items)-1}\x00"
            return f
        text = re.sub(r"\$\$(.+?)\$\$", rep(True), text, flags=re.S)
        return re.sub(r"\$([^$]+)\$", rep(False), text)

    def render(self, text):
        r = subprocess.run(["node", os.path.join(HERE, "katex_render.js")], input=json.dumps(self.items),
                           capture_output=True, text=True, cwd=HERE)
        if r.returncode:
            chk = ("const k=require('katex');const a=JSON.parse(require('fs').readFileSync(0,'utf8'));"
                   "a.forEach(([t,d],i)=>{try{k.renderToString(t,{displayMode:d,throwOnError:true})}catch(e){console.log(i+' :: '+t.slice(0,160)+' :: '+e.message.slice(0,160))}})")
            print(subprocess.run(["node", "-e", chk], input=json.dumps(self.items), capture_output=True, text=True).stdout)
            raise SystemExit("KaTeX failed")
        out = json.loads(r.stdout)
        return re.sub(r"\x00M(\d+)\x00", lambda m: out[int(m.group(1))], text)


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
    return svg.replace("<svg ", f'<svg id="{tag}-root" ', 1)


def figure(name, caption):
    return f'<figure class="fig">{load_svg(name)}<figcaption><strong>Picture.</strong> {caption}</figcaption></figure>'


def words_box(entries):
    return '<div class="words"><h4>Words you need</h4><dl>' + "".join(f"<dt>{t}</dt><dd>{d}</dd>" for t, d in entries) + "</dl></div>"


def table(head, rows):
    h = "".join(f"<th>{c}</th>\n" for c in head)
    b = "".join("<tr>\n" + "".join(f"<td>{c}</td>\n" for c in r) + "</tr>\n" for r in rows)
    return f'<div class="tw"><table>\n<thead>\n<tr>\n{h}</tr>\n</thead>\n<tbody>\n{b}</tbody>\n</table></div>\n'


def deriv(rows):
    return '<p><strong>Derivation.</strong></p>\n' + table(["#", "Step", "Why"], [(i, s, w) for i, (s, w) in enumerate(rows, 1)])


def disp(tex):
    return f'<p class="katex-block">$${tex}$$</p>\n'


def plain_key(fragment):
    """Sort key for a glossary term: text without tags or KaTeX MathML."""
    s = re.sub(r'<span class="katex-mathml">.*?</math></span>', "", fragment, flags=re.S)
    s = html.unescape(re.sub(r"<[^>]+>", "", s))
    return re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()


def add_glossary(page, entries, where_label):
    """Insert (term_html, def_html, cards) entries alphabetically into the page's glossary; update the count."""
    i = page.index('<div class="gloss"><dl>') + len('<div class="gloss"><dl>')
    j = page.index("</dl></div>", i)
    pairs = re.findall(r"(<dt>.*?</dt><dd>.*?</dd>)", page[i:j], flags=re.S)
    assert "".join(pairs) == page[i:j], "glossary structure not as expected"
    new = [f'<dt>{t}</dt><dd>{d} <span class="where">({w})</span></dd>' for t, d, w in entries]
    allp = sorted(pairs + new, key=lambda p: plain_key(re.match(r"<dt>(.*?)</dt>", p, flags=re.S).group(1)))
    page = page[:i] + "".join(allp) + page[j:]
    m = re.search(r"\((\d+) terms\)", page)
    return page.replace(m.group(0), f"({int(m.group(1)) + len(entries)} terms)", 1)
