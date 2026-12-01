"""Hand-built diagrams for guide 4."""
import sys; sys.path.insert(0, "/home/claude/tools")
from diaglib import *
# ---------- L10 opener: encoding vs identification ----------
b = []
for y, title, uk, hk, lab_u, lab_h in [(70, "Encoding (Lectures 6–9)", "unknown", "known", "dg-s1", "dg-ln"),
                                       (200, "Identification (Lectures 10–11)", "known", "unknown", "dg-ln", "dg-s1")]:
    b.append(txt(20, y - 38, title, 14, weight=600))
    b.append(txt(24, y + 5, "stimulus u", 13.5)); b.append(txt(24, y + 23, uk, 11.5, cls="dg-tm"))
    b.append(arrow(110, y, 160, y))
    b.append(rect(164, y - 24, 130, 48)); b.append(txt(229, y + 2, "filter h", 13.5, "middle")); b.append(txt(229, y + 18, hk, 11.5, "middle", cls="dg-tm"))
    b.append(arrow(298, y, 340, y))
    b.append(rect(344, y - 24, 120, 48)); b.append(txt(404, y + 5, "IAF neuron", 13, "middle"))
    b.append(arrow(468, y, 510, y))
    for k, dx in enumerate([0, 10, 17, 30, 37, 49]):
        b.append(line(516 + dx, y - 10, 516 + dx, y + 10, "dg-s2", w=1.8))
    b.append(txt(590, y + 5, "spike times: known", 13))
    rx = 164 if hk == "unknown" else 24
    b.append(f'<rect x="{(162 if hk == "unknown" else 18)}" y="{y - 28}" width="{(134 if hk == "unknown" else 92)}" height="56" rx="8" fill="none" stroke="var(--s1)" stroke-width="2.4" stroke-dasharray="6 4"/>')
b.append(txt(400, 272, "u * h = h * u: the neuron cannot tell which one is “the signal”, so the same decoder solves both problems.", 13, "middle"))
svg("l10-0-duality", 820, 286, "".join(b),
    "Top: in encoding the stimulus is unknown and the filter known. Bottom: in identification the stimulus is known and the filter unknown. Because convolution commutes, the same decoder handles both.")

# ---------- L10.1: LPUs ----------
b = []
def box(x, y, k, name):
    return [rect(x - 42, y - 20, 84, 40), txt(x, y + 5, k, 13.5, "middle", 600), txt(x, y + 34, name, 10.5, "middle", cls="dg-tm")]
b.append(txt(60, 85, "odour", 13, "middle", italic=True)); b.append(arrow(88, 80, 156, 80, "dg-ln", w=1.4, head=8))
b += box(200, 80, "AL", "antennal lobe")
b += box(390, 40, "MB", "mushroom body"); b += box(390, 130, "LH", "lateral horn")
b.append(arrow(242, 74, 346, 46, "dg-ln", w=1.4, head=8)); b.append(arrow(242, 86, 346, 124, "dg-ln", w=1.4, head=8))
b.append(txt(60, 235, "light", 13, "middle", italic=True)); b.append(arrow(88, 230, 156, 230, "dg-ln", w=1.4, head=8))
b += box(200, 230, "MED", "medulla")
b.append(rect(470, 186, 320, 92, "dg-box", r=10, dash="5 4")); b.append(txt(630, 206, "central complex", 12, "middle", cls="dg-tm"))
b += box(530, 238, "EB", "ellipsoid body"); b += box(630, 238, "FB", "fan-shaped"); b += box(730, 238, "PB", "protocerebral br.")
b.append(f'<path class="dg-ln" stroke-dasharray="4 3" d="M 242 230 C 330 230, 380 236, 466 236"/>'); b.append(arrow(458, 236, 468, 236, "dg-ln", w=1.4, head=8))
b.append(txt(350, 222, "via other LPUs", 11, "middle", cls="dg-tm"))
b.append(txt(410, 304, "Each box is a local processing unit (LPU): a neuropil with its own local neurons; projection neurons connect LPUs.", 12, "middle", cls="dg-tm"))
b.append(txt(410, 320, "A sketch of a few of the LPUs named on slides 15 to 29, not the fly's wiring diagram.", 12, "middle", cls="dg-tm"))
svg("l10-1-lpu", 820, 330, "".join(b),
    "Sketch of fly brain local processing units: odour enters the antennal lobe, which projects to the mushroom body and lateral horn; light enters the medulla, which reaches the central complex through other units.")
