"""Hand-built diagrams for guide 1, Lecture 3."""
import sys; sys.path.insert(0, "/home/claude/tools")
from diaglib import *

# ---------- L3.1: Chua's quartet ----------
b = []
P = {"v": (150, 60), "i": (530, 60), "q": (530, 250), "φ": (150, 250)}
def node(k, sub):
    x, y = P[k]
    return [f'<circle class="dg-box" cx="{x}" cy="{y}" r="30"/>', txt(x, y + 7, k, 20, "middle", 600, italic=True),
            txt(x, y + 50 if y > 100 else y - 40, sub, 12, "middle", cls="dg-tm")]
b += node("v", "voltage"); b += node("i", "current"); b += node("q", "charge = ∫ i dt"); b += node("φ", "flux = ∫ v dt")
def edge(a, c, label, cls="dg-ln", lx=0, ly=0, anchor="middle", dash=None):
    (x1, y1), (x2, y2) = P[a], P[c]
    dx, dy = x2 - x1, y2 - y1; L = (dx*dx + dy*dy) ** 0.5; ux, uy = dx / L, dy / L
    o = [line(x1 + 32*ux, y1 + 32*uy, x2 - 32*ux, y2 - 32*uy, cls, dash=dash, w=2.2 if cls != "dg-ln" else 1.6)]
    o.append(txt((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, label, 13.5, anchor))
    return o
b += edge("v", "i", "resistor  R = dv/di", ly=-10)
b += edge("i", "q", "i = dq/dt  (definition)", lx=14, ly=5, anchor="start", dash="5 4")
b += edge("v", "φ", "v = dφ/dt  (definition)", lx=-14, ly=5, anchor="end", dash="5 4")
b += edge("q", "φ", "memristor  M = dφ/dq", "dg-s1", ly=24)
import math
def diag(a, c, label, frac=0.3):
    (x1, y1), (x2, y2) = P[a], P[c]
    o = [line(x1 + (x2-x1)*0.08, y1 + (y2-y1)*0.16, x2 - (x2-x1)*0.08, y2 - (y2-y1)*0.16)]
    px, py = x1 + (x2 - x1) * frac, y1 + (y2 - y1) * frac
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    if ang > 90 or ang < -90: ang += 180
    o.append(f'<g transform="rotate({ang:.1f} {px:.1f} {py:.1f})">' + txt(px, py - 11, label, 13, "middle") + '</g>')
    return o
b += diag("v", "q", "capacitor  C = dq/dv")
b += diag("i", "φ", "inductor  L = dφ/di")
svg("l3-1-quartet", 680, 320, "".join(b),
    "Four circuit variables v, i, q, phi. Resistor links v and i, capacitor q and v, inductor phi and i, and the memristor links phi and q.")

# ---------- L3 opener: multiplicative-coupled HH and IAF block diagrams ----------
b = []
def summer(x, y):
    return [f'<circle class="dg-box" cx="{x}" cy="{y}" r="13"/>', txt(x, y + 5, "+", 16, "middle", 700)]
def mult(x, y):
    return [f'<circle class="dg-box" cx="{x}" cy="{y}" r="13"/>', txt(x, y + 5, "×", 16, "middle", 700)]
y = 62
b.append(txt(20, 24, "Hodgkin-Huxley neuron with multiplicative coupling", 14, weight=600))
b.append(txt(20, y + 5, "u(t)", 14, italic=True)); b.append(arrow(52, y, 98, y))
b += summer(112, y); b.append(txt(112, y + 46, "b", 14, "middle", italic=True)); b.append(arrow(112, y + 32, 112, y + 14))
b.append(arrow(126, y, 178, y)); b.append(txt(152, y - 10, "speed", 11, "middle", cls="dg-tm"))
b += mult(192, y)
b.append(arrow(206, y, 246, y))
b.append(rect(250, y - 24, 130, 48)); b.append(txt(315, y + 5, "integrator", 13, "middle"))
b.append(arrow(384, y, 438, y)); b.append(txt(411, y - 10, "state y", 11, "middle", cls="dg-tm"))
b.append(rect(442, y - 24, 150, 48)); b.append(txt(517, y - 2, "spike at each", 12.5, "middle")); b.append(txt(517, y + 14, "voltage peak", 12.5, "middle"))
b.append(arrow(596, y, 640, y)); b.append(txt(648, y + 5, "t_k", 14, italic=True))
b.append(line(411, y, 411, y + 78)); b.append(rect(250, y + 56, 130, 44)); b.append(txt(315, y + 83, "f(y, I)", 14, "middle", italic=True))
b.append(line(411, y + 78, 384, y + 78)); b.append(line(250, y + 78, 192, y + 78)); b.append(arrow(192, y + 78, 192, y + 14))
b.append(txt(250, y + 118, "the Hodgkin-Huxley velocity field: four equations, fixed loop", 11.5, cls="dg-tm"))
y2 = 238
b.append(txt(20, y2 - 38, "Ideal integrate-and-fire (IAF) neuron", 14, weight=600))
b.append(txt(20, y2 + 5, "u(t)", 14, italic=True)); b.append(arrow(52, y2, 98, y2))
b += summer(112, y2); b.append(txt(112, y2 + 46, "b", 14, "middle", italic=True)); b.append(arrow(112, y2 + 32, 112, y2 + 14))
b.append(arrow(126, y2, 246, y2))
b.append(rect(250, y2 - 24, 130, 48)); b.append(txt(315, y2 + 5, "integrator", 13, "middle"))
b.append(arrow(384, y2, 438, y2))
b.append(rect(442, y2 - 24, 150, 48)); b.append(txt(517, y2 - 2, "fire when the integral", 12.5, "middle")); b.append(txt(517, y2 + 14, "reaches δ_{k+1} − δ_k", 12.5, "middle"))
b.append(arrow(596, y2, 640, y2)); b.append(txt(648, y2 + 5, "t_k", 14, italic=True))
b.append(line(517, y2 + 24, 517, y2 + 50, dash="4 3")); b.append(line(517, y2 + 50, 315, y2 + 50, dash="4 3")); b.append(arrow(315, y2 + 50, 315, y2 + 26))
b.append(txt(416, y2 + 66, "reset to 0 after each spike", 11.5, "middle", cls="dg-tm"))
svg("l3-0-blocks", 700, 316, "".join(b),
    "Top: input plus bias multiplies the Hodgkin-Huxley velocity field, then integrate; spikes at voltage peaks. "
    "Bottom: integrate-and-fire neuron: input plus bias is integrated until a threshold, spike, reset.")
