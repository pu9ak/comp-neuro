"""Helpers for hand-built, theme-adaptive SVG diagrams."""
import math, re
OUT = "/home/claude/work/figs"

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def txt(x, y, s, size=13, anchor="start", weight=400, cls="dg-t", italic=False):
    """Text with simple subscripts: a_{bc} or a_b."""
    parts = re.split(r"(_\{[^}]*\}|_[A-Za-z0-9])", s)
    out = []
    for p in parts:
        if not p: continue
        if p.startswith("_"):
            sub = p[2:-1] if p.startswith("_{") else p[1:]
            out.append(f'<tspan baseline-shift="sub" font-size="{size*0.72:.1f}">{esc(sub)}</tspan>')
        else:
            out.append(esc(p))
    st = ' font-style="italic"' if italic else ""
    return (f'<text class="{cls}" x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}"{st}>{"".join(out)}</text>')

def line(x1, y1, x2, y2, cls="dg-ln", dash=None, w=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    sw = f' stroke-width="{w}"' if w else ""
    return f'<line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{d}{sw}/>'

def arrow(x1, y1, x2, y2, cls="dg-ln", w=1.6, head=8):
    ang = math.atan2(y2 - y1, x2 - x1)
    hx1 = x2 - head * math.cos(ang - 0.42); hy1 = y2 - head * math.sin(ang - 0.42)
    hx2 = x2 - head * math.cos(ang + 0.42); hy2 = y2 - head * math.sin(ang + 0.42)
    return (line(x1, y1, x2, y2, cls, w=w) +
            f'<polygon class="{cls}-fill" points="{x2},{y2} {hx1:.1f},{hy1:.1f} {hx2:.1f},{hy2:.1f}"/>')

def rect(x, y, w, h, cls="dg-box", r=6, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"{d}/>'

STYLE = """<style>
.dg-t{fill:var(--ink);font-family:var(--display)}
.dg-tm{fill:var(--muted);font-family:var(--display)}
.dg-ln{stroke:var(--ink);stroke-width:1.6;fill:none}
.dg-ln-fill{fill:var(--ink)}
.dg-s1{stroke:var(--s1);stroke-width:2.2;fill:none}.dg-s1-fill{fill:var(--s1)}
.dg-s2{stroke:var(--s2);stroke-width:2.2;fill:none}.dg-s2-fill{fill:var(--s2)}
.dg-box{fill:var(--surface);stroke:var(--ink);stroke-width:1.4}
.dg-mem{fill:var(--rule);stroke:var(--muted);stroke-width:1}
</style>"""

def svg(name, w, h, body, alt):
    s = (f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" '
         f'aria-label="{esc(alt)}">{STYLE}{body}</svg>')
    open(f"{OUT}/{name}.svg", "w").write(s)
    print(name, len(s))

