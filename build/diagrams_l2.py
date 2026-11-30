"""Hand-built diagrams for guide 1, Lecture 2 (theme-adaptive: colours are CSS variables)."""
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

# ---------- Opener: the course pipeline ----------
b = []
y = 78
# input signal
pts = " ".join(f"{20 + i:.0f},{y - 18*math.sin(i/9) - 8*math.sin(i/4.1):.1f}" for i in range(0, 92))
b.append(f'<polyline class="dg-s1" points="{pts}"/>')
b.append(txt(62, 34, "input u(t)", 13, "middle"))
b.append(arrow(118, y, 150, y))
b.append(rect(154, 42, 180, 72))
b.append(txt(244, 70, "Neuron", 15, "middle", 600))
b.append(txt(244, 90, "Hodgkin-Huxley model", 12.5, "middle"))
b.append(txt(244, 106, "Lecture 2", 12, "middle", cls="dg-tm"))
b.append(arrow(338, y, 370, y))
for xs in [382, 397, 419, 437, 462, 476]:
    b.append(line(xs, y - 22, xs, y + 22, "dg-s2"))
b.append(txt(429, 34, "spike times t_k", 13, "middle"))
b.append(arrow(490, y, 522, y))
b.append(rect(526, 42, 150, 72))
b.append(txt(601, 76, "Decoder", 15, "middle", 600))
b.append(txt(601, 96, "Lectures 6–7", 12, "middle", cls="dg-tm"))
b.append(arrow(680, y, 708, y))
pts = " ".join(f"{712 + i*0.85:.1f},{y - 18*math.sin(i/9) - 8*math.sin(i/4.1):.1f}" for i in range(0, 92))
b.append(f'<polyline class="dg-s1" points="{pts}"/>')
b.append(txt(752, 34, "recovered u(t)", 13, "middle"))
# equivalence row
b.append(rect(154, 150, 180, 60, dash="5 4"))
b.append(txt(244, 176, "Integrate-and-fire circuit", 13, "middle", 600))
b.append(txt(244, 196, "one equation, Lectures 3–4", 12, "middle", cls="dg-tm"))
b.append(line(244, 114, 244, 150, "dg-ln", dash="3 3"))
b.append(txt(254, 136, "same spike times for the same input = “I/O equivalent”", 12.5))
b.append(txt(526, 176, "Lecture 5: synapses connect one", 12.5))
b.append(txt(526, 194, "neuron’s spikes to the next neuron", 12.5))
svg("l2-0-course", 800, 222, "".join(b),
    "Course pipeline: input signal into a Hodgkin-Huxley neuron, out come spike times, a decoder recovers the input. "
    "An integrate-and-fire circuit produces the same spike times.")

# ---------- L2.1: membrane, two pushes on K+ ----------
b = []
W, H = 780, 300
b.append(f'<rect x="352" y="40" width="40" height="88" class="dg-mem"/>')
b.append(f'<rect x="352" y="160" width="40" height="88" class="dg-mem"/>')
b.append(txt(372, 32, "membrane", 12, "middle", cls="dg-tm"))
b.append(txt(372, 150, "pore", 11, "middle", cls="dg-tm"))
for yy in range(52, 248, 22):
    if 110 < yy < 170: continue
    b.append(txt(343, yy + 5, "−", 15, "middle", 700))
    b.append(txt(402, yy + 5, "+", 14, "middle", 700))
b.append(txt(30, 60, "Inside", 16, weight=600))
b.append(txt(30, 90, "K^+  400 mM", 14).replace("^+", "⁺"))
b.append(txt(30, 112, "Na⁺   50 mM", 14))
b.append(txt(750, 60, "Outside", 16, "end", 600))
b.append(txt(750, 90, "K⁺   20 mM", 14, "end"))
b.append(txt(750, 112, "Na⁺  440 mM", 14, "end"))
b.append(arrow(250, 132, 500, 132, "dg-s1", w=2.4, head=10))
b.append(txt(240, 137, "1  diffusion pushes K⁺ out (high → low)", 13, "end"))
b.append(arrow(500, 158, 250, 158, "dg-s2", w=2.4, head=10))
b.append(txt(510, 163, "2  the field pulls K⁺ back (inside is −)", 13))
b.append(txt(390, 230 + 44, "Balance (no net K⁺ current) at  V_{in} − V_{out} = E_K = 58·log_{10}(20/400) ≈ −75 mV", 13.5, "middle", 600))
svg("l2-1-membrane", W, H, "".join(b),
    "Membrane with K+ at 400 mM inside and 20 mM outside. Diffusion pushes K+ out; the negative inside pulls it back. "
    "They balance at E_K, about minus 75 mV.")

# ---------- L2.2: equivalent circuit, and its collapse ----------
b = []
TOP, BOT = 52, 250
def branch_gE(x, g, E):
    o = [line(x, TOP, x, 92)]
    o.append(rect(x - 9, 92, 18, 44, "dg-box", r=2))
    o.append(txt(x + 14, 119, g, 13))
    o.append(line(x, 136, x, 172))
    o.append(line(x - 16, 172, x + 16, 172, "dg-ln", w=2.2))
    o.append(line(x - 8, 180, x + 8, 180, "dg-ln", w=2.2))
    o.append(txt(x + 14, 184, E, 13))
    o.append(line(x, 180, x, BOT))
    return o
def branch_C(x, label="C"):
    return [line(x, TOP, x, 142), line(x - 18, 142, x + 18, 142, "dg-ln", w=2.2),
            line(x - 18, 152, x + 18, 152, "dg-ln", w=2.2), line(x, 152, x, BOT), txt(x + 24, 152, label, 13)]
def branch_I(x):
    return [line(x, TOP, x, 134), f'<circle class="dg-box" cx="{x}" cy="151" r="17"/>', arrow(x, 140, x, 162),
            line(x, 168, x, BOT), txt(x - 24, 156, "I", 14, "end", italic=True)]
def rails(x1, x2):
    return [line(x1, TOP, x2, TOP), line(x1, BOT, x2, BOT)]
b += rails(70, 410)
b += branch_I(70)
for x, g, E in [(150, "g_{Na}", "E_{Na}"), (230, "g_K", "E_K"), (310, "g_L", "E_L")]:
    b += branch_gE(x, g, E)
b += branch_C(390)
b.append(txt(240, 40, "Outside", 13, "middle", cls="dg-tm"))
b.append(txt(240, 270, "Inside  (V = V_{in} − V_{out})", 13, "middle", cls="dg-tm"))
b.append(arrow(455, 151, 510, 151, "dg-ln", w=1.8, head=9))
b.append(txt(482, 140, "same as", 12, "middle", cls="dg-tm"))
b += rails(560, 720)
b += branch_I(560)
b += branch_gE(640, "g_{inp}", "E_{equiv}")
b += branch_C(720)
b.append(txt(640, 40, "Outside", 13, "middle", cls="dg-tm"))
b.append(txt(640, 270, "Inside", 13, "middle", cls="dg-tm"))
b.append(txt(205, 300, "g_{inp} = g_{Na} + g_K + g_L", 13.5, "middle", 600)); b.append(txt(560, 300, "E_{equiv} = (g_{Na}E_{Na} + g_KE_K + g_LE_L) / g_{inp}", 13.5, "middle", 600))
svg("l2-2-circuit", 800, 316, "".join(b),
    "Membrane patch circuit: input current source, three conductance-battery branches for Na, K and leak, and the membrane capacitor, "
    "all in parallel. Equivalent to one conductance g_inp with battery E_equiv in parallel with C.")
