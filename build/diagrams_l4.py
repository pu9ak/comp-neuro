"""Hand-built diagrams for guide 1, Lecture 4."""
import sys, math; sys.path.insert(0, "/home/claude/tools")
from diaglib import *

def P(cx, cy, rx, ry, a):
    r = math.radians(a); return (cx + rx * math.cos(r), cy - ry * math.sin(r))
def arc(cx, cy, rx, ry, a0, a1, cls, n=40):
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (P(cx, cy, rx, ry, a0 + (a1 - a0) * k / n) for k in range(n + 1)))
    return f'<polyline class="{cls}" points="{pts}"/>'
def dot(x, y, cls="dg-ln-fill", r=6): return f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="{r}"/>'

# ---------- Opener: multiplicative vs additive input ----------
b = []
for cx, title in [(190, "Multiplicative input (Lecture 3)"), (580, "Additive input (Lecture 4)")]:
    cy, rx, ry = 165, 125, 78
    b.append(f'<ellipse class="dg-ln" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/>')
    sx, sy = P(cx, cy, rx, ry, 90)
    b.append(line(sx, sy - 9, sx, sy + 9, "dg-s2", w=3))
    b.append(txt(sx, sy - 16, "spike", 12, "middle", cls="dg-tm"))
    b.append(txt(cx, 28, title, 14, "middle", 600))
    # direction of travel
    ax_, ay_ = P(cx, cy, rx, ry, 330); bx_, by_ = P(cx, cy, rx, ry, 338)
    b.append(arrow(ax_, ay_, bx_, by_, "dg-ln", w=1.6, head=9))
cx, cy, rx, ry = 190, 165, 125, 78
x0, y0 = P(cx, cy, rx, ry, 200)
b.append(arc(cx, cy, rx, ry, 200, 245, "dg-s1"))
x1, y1 = P(cx, cy, rx, ry, 245); x1b, y1b = P(cx, cy, rx, ry, 249)
b.append(arrow(x1, y1, x1b, y1b, "dg-s1", w=2.2, head=10))
b.append(dot(x0, y0))
b.append(txt(cx, cy - 26, "the state stays on the loop;", 12.5, "middle"))
b.append(txt(cx, cy - 8, "the input only sets its speed", 12.5, "middle"))
b.append(txt(cx, 278, "exact: same path, warped clock", 12.5, "middle", 600))
cx = 580
x0, y0 = P(cx, cy, rx, ry, 200)
b.append(dot(x0, y0))
qx, qy = x0 + 58, y0
b.append(arrow(x0 + 7, y0, qx - 4, qy, "dg-s1", w=2.4, head=10))
b.append(txt(x0 + 30, y0 + 20, "kick", 12, "middle"))
b.append(f'<circle class="dg-box" cx="{qx:.1f}" cy="{qy:.1f}" r="5"/>')
rx2, ry2 = P(cx, cy, rx, ry, 252)
b.append(f'<path class="dg-ln" stroke-dasharray="4 3" d="M {qx:.1f} {qy:.1f} Q {qx + 12:.1f} {qy + 40:.1f} {rx2:.1f} {ry2:.1f}"/>')
b.append(dot(rx2, ry2, r=5))
gx, gy = P(cx, cy, rx, ry, 222)
b.append(f'<circle class="dg-box" cx="{gx:.1f}" cy="{gy:.1f}" r="5" stroke-dasharray="2 2"/>')
b.append(txt(gx - 14, gy + 24, "where it would be", 11, "end", cls="dg-tm"))
b.append(txt(rx2 + 10, ry2 + 22, "back on the loop, further along", 11, "start", cls="dg-tm"))
b.append(txt(cx, cy - 26, "a kick pushes the state off the loop;", 12.5, "middle"))
b.append(txt(cx, cy - 8, "it returns at a shifted phase", 12.5, "middle"))
b.append(txt(cx, 278, "approximate: keep only the phase shift", 12.5, "middle", 600))
svg("l4-0-phase", 780, 292, "".join(b),
    "Left: with multiplicative input the state stays on the limit cycle and only its speed changes. "
    "Right: an additive kick pushes the state off the cycle and it returns further along, so the next spike comes early.")

# ---------- block-diagram helpers ----------
def summer(x, y, signs=None):
    o = [f'<circle class="dg-box" cx="{x}" cy="{y}" r="13"/>', txt(x, y + 5, "Σ", 14, "middle", 700)]
    return o
def mult(x, y):
    return [f'<circle class="dg-box" cx="{x}" cy="{y}" r="13"/>', txt(x, y + 5, "×", 16, "middle", 700)]

# ---------- L4.1: ASDM ----------
b = []; y = 70
b.append(txt(18, y + 5, "u(t)", 14, italic=True)); b.append(arrow(50, y, 96, y))
b += summer(110, y); b.append(txt(100, y - 18, "+", 12, "middle")); b.append(txt(124, y + 30, "−", 14, "middle", 700))
b.append(arrow(124, y, 190, y)); b.append(txt(157, y - 10, "u − z", 11, "middle", cls="dg-tm"))
b.append(rect(194, y - 24, 120, 48)); b.append(txt(254, y + 5, "integrator", 13, "middle"))
b.append(arrow(318, y, 372, y)); b.append(txt(345, y - 10, "y", 12, "middle", cls="dg-tm", italic=True))
b.append(rect(376, y - 34, 150, 68))
hx, hy = 451, y
b.append(f'<polyline class="dg-ln" points="{hx-38},{hy+16} {hx+14},{hy+16} {hx+14},{hy-16} {hx+38},{hy-16}"/>')
b.append(f'<polyline class="dg-ln" points="{hx-38},{hy+16} {hx-14},{hy+16} {hx-14},{hy-16} {hx+38},{hy-16}" stroke-dasharray="3 3"/>')
b.append(txt(hx + 14, hy + 30, "+δ", 10.5, "middle", cls="dg-tm")); b.append(txt(hx - 14, hy + 30, "−δ", 10.5, "middle", cls="dg-tm"))
b.append(txt(451, y - 42, "Schmitt trigger", 12, "middle", cls="dg-tm"))
b.append(arrow(530, y, 600, y)); b.append(txt(610, y + 5, "z(t) = ±b", 14, italic=True))
b.append(line(570, y, 570, y + 88)); b.append(line(570, y + 88, 110, y + 88)); b.append(arrow(110, y + 88, 110, y + 14))
b.append(txt(340, y + 106, "z is fed back: the integrator climbs while z = −b and falls while z = +b", 11.5, "middle", cls="dg-tm"))
svg("l4-1-asdmblock", 720, 196, "".join(b),
    "ASDM: input minus feedback z is integrated; a Schmitt trigger with thresholds plus and minus delta sets z to plus or minus b; z is fed back.")

# ---------- L4.2: LIF ----------
b = []; y = 64
b.append(txt(14, y + 5, "u(t)", 14, italic=True)); b.append(arrow(46, y, 92, y))
b += summer(106, y); b.append(txt(106, y + 46, "b", 14, "middle", italic=True)); b.append(arrow(106, y + 32, 106, y + 14))
b.append(arrow(120, y, 176, y)); b.append(txt(148, y - 10, "i(t)", 11.5, "middle", cls="dg-tm", italic=True))
b.append(rect(180, y - 30, 170, 60)); b.append(txt(265, y - 6, "RC low-pass filter", 13, "middle"))
b.append(txt(265, y + 14, "C dV/dt = i − V/R", 12, "middle", cls="dg-tm"))
b.append(arrow(354, y, 410, y)); b.append(txt(382, y - 10, "V(t)", 11.5, "middle", cls="dg-tm", italic=True))
b.append(rect(414, y - 24, 150, 48)); b.append(txt(489, y - 2, "spike when", 12.5, "middle")); b.append(txt(489, y + 14, "V reaches δ", 12.5, "middle"))
b.append(arrow(568, y, 612, y)); b.append(txt(620, y + 5, "t_k", 14, italic=True))
b.append(line(489, y + 24, 489, y + 52, dash="4 3")); b.append(line(489, y + 52, 265, y + 52, dash="4 3")); b.append(arrow(265, y + 52, 265, y + 32))
b.append(txt(377, y + 68, "discharge the capacitor: V → 0", 11.5, "middle", cls="dg-tm"))
svg("l4-2-lifblock", 680, 150, "".join(b),
    "LIF neuron: input plus bias drives an RC low-pass filter; a spike is emitted when V reaches delta, and V is reset to 0.")

# ---------- L4.6: PIF ----------
b = []; y = 70
b.append(txt(14, y + 5, "u(t)", 14, italic=True)); b.append(arrow(46, y, 92, y))
b += mult(106, y)
b.append(rect(56, y + 50, 100, 40)); b.append(txt(106, y + 75, "ψ(t − t_k)", 13, "middle", italic=True)); b.append(arrow(106, y + 50, 106, y + 14))
b.append(txt(106, y + 108, "iPRC, read off at the", 11, "middle", cls="dg-tm")); b.append(txt(106, y + 122, "time since the last spike", 11, "middle", cls="dg-tm"))
b.append(arrow(120, y, 186, y)); b.append(txt(153, y - 10, "project", 11, "middle", cls="dg-tm"))
b += summer(200, y); b.append(txt(200, y + 46, "1", 14, "middle")); b.append(arrow(200, y + 32, 200, y + 14))
b.append(arrow(214, y, 266, y))
b.append(rect(270, y - 24, 120, 48)); b.append(txt(330, y + 5, "integrator", 13, "middle"))
b.append(arrow(394, y, 446, y))
b.append(rect(450, y - 24, 160, 48)); b.append(txt(530, y - 2, "fire when the integral", 12.5, "middle")); b.append(txt(530, y + 14, "reaches δ_{k+1} − δ_k", 12.5, "middle"))
b.append(arrow(614, y, 656, y)); b.append(txt(664, y + 5, "t_k", 14, italic=True))
b.append(line(530, y + 24, 530, y + 52, dash="4 3")); b.append(line(530, y + 52, 330, y + 52, dash="4 3")); b.append(arrow(330, y + 52, 330, y + 26))
b.append(txt(430, y + 68, "reset to 0", 11.5, "middle", cls="dg-tm"))
svg("l4-6-pifblock", 700, 206, "".join(b),
    "Reduced PIF neuron: the input is multiplied by the iPRC at the time since the last spike, 1 is added, the sum is integrated, and a spike is emitted at the threshold.")
