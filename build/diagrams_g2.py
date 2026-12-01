"""Hand-built diagrams for guide 2."""
import sys, math; sys.path.insert(0, "/home/claude/tools")
from diaglib import *
# ---------- L7 opener: measuring a vector by projections ----------
b = []
ox, oy = 150, 270
ux, uy = 170, -150   # the unknown u
def unit(a): r = math.radians(a); return math.cos(r), -math.sin(r)
b.append(arrow(ox, oy, ox + ux, oy + uy, "dg-s1", w=2.6, head=11))
b.append(txt(ox + ux + 8, oy + uy - 6, "u (unknown)", 14, weight=600))
for ang, lab, dx, dy in [(8, "χ₁", 14, 6), (78, "χ₂", -6, -12)]:
    ex, ey = unit(ang); L = 235
    b.append(line(ox, oy, ox + ex * L, oy + ey * L, "dg-ln", w=1.6))
    b.append(txt(ox + ex * L + dx, oy + ey * L + dy, lab, 14, "start", 600))
    pr = ux * ex + (-uy) * (-ey) if False else (ux * ex + uy * ey)
    px, py = ox + ex * pr, oy + ey * pr
    b.append(line(ox + ux, oy + uy, px, py, "dg-ln", dash="4 3", w=1.1))
    b.append(f'<circle class="dg-s2-fill" cx="{px:.1f}" cy="{py:.1f}" r="5"/>')
    if lab == "χ₁": b.append(txt(px, py + 26, "q₁ = ⟨u, χ₁⟩", 13, "middle"))
    else: b.append(txt(px - 12, py + 5, "q₂ = ⟨u, χ₂⟩", 13, "end"))
b.append(txt(470, 70, "Each spike interval hands the reader one number:", 13.5))
b.append(txt(470, 92, "the projection of the unknown stimulus u onto a", 13.5))
b.append(txt(470, 114, "known direction χ_k, set by the circuit.", 13.5))
b.append(txt(470, 150, "If the known directions span the space (enough", 13.5))
b.append(txt(470, 172, "spikes), the projections pin u down. Solving for it", 13.5))
b.append(txt(470, 194, "is one linear system, Gc = q, whatever the circuit.", 13.5))
svg("l7-0-geometry", 820, 306, "".join(b),
    "An unknown vector u and two known directions chi 1 and chi 2; the reader knows only the projections of u onto them, which together determine u.")
