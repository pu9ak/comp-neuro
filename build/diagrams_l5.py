"""Hand-built diagrams for guide 1, Lecture 5."""
import sys, math; sys.path.insert(0, "/home/claude/tools")
from diaglib import *

# ---------- Opener: the chain from presynaptic spike to postsynaptic current ----------
b = []
boxes = [(14, "Presynaptic", "spike V_{pre}(t)", "Lectures 2–4"),
         (210, "Transmitter", "[NT] = sigmoid(V_{pre})", "card L5.4"),
         (406, "Receptor gate s", "same equation as n", "cards L5.4–L5.6"),
         (602, "Postsynaptic", "branch ḡ s (V − E_S)", "card L5.2")]
for x, t1, t2, t3 in boxes:
    b.append(rect(x, 40, 170, 70)); b.append(txt(x + 85, 68, t1, 13.5, "middle", 600)); b.append(txt(x + 85, 90, t2, 12, "middle"))
    b.append(txt(x + 85, 130, t3, 11.5, "middle", cls="dg-tm"))
for x in [184, 380, 576]:
    b.append(arrow(x, 75, x + 24, 75))
b.append(txt(400, 168, "Nothing here is new machinery: the gate is Lecture 2’s first-order kinetics (card L2.3),", 12.5, "middle"))
b.append(txt(400, 188, "and the synapse is one more conductance-and-battery branch in the membrane circuit (card L2.2).", 12.5, "middle"))
svg("l5-0-chain", 800, 204, "".join(b),
    "Presynaptic spike sets the transmitter concentration, which drives a receptor gate, which sets a conductance branch in the postsynaptic membrane.")

# ---------- L5.1: the synapse, numbered ----------
b = []
# presynaptic terminal
b.append('<path class="dg-box" d="M 200 20 L 560 20 Q 600 20 600 60 L 600 150 Q 600 170 580 170 L 180 170 Q 160 170 160 150 L 160 60 Q 160 20 200 20 Z"/>')
b.append(txt(380, 42, "presynaptic terminal (end of the axon)", 12.5, "middle", cls="dg-tm"))
for (vx, vy) in [(230, 80), (300, 70), (470, 75), (530, 95), (260, 125)]:
    b.append(f'<circle class="dg-box" cx="{vx}" cy="{vy}" r="16"/>')
    for dx, dy in [(-5, -4), (5, -3), (0, 5)]:
        b.append(f'<circle class="dg-s2-fill" cx="{vx+dx}" cy="{vy+dy}" r="2.6"/>')
# fusing vesicle releasing transmitter
b.append('<path class="dg-box" d="M 365 170 Q 365 140 390 140 Q 415 140 415 170"/>')
for (dx, dy) in [(380, 184), (396, 192), (372, 200), (404, 206), (388, 214)]:
    b.append(f'<circle class="dg-s2-fill" cx="{dx}" cy="{dy}" r="2.8"/>')
# Ca channels
for cx_ in [320, 450]:
    b.append(rect(cx_ - 7, 160, 14, 20, "dg-box", r=2)); b.append(arrow(cx_, 205, cx_, 172, "dg-s1", w=1.8, head=7))
    b.append(txt(cx_ + 10, 215, "Ca²⁺", 11, "start"))
# postsynaptic membrane
b.append('<path class="dg-box" d="M 150 232 L 610 232 L 610 300 L 150 300 Z"/>')
b.append(txt(380, 290, "postsynaptic membrane (dendrite)", 12.5, "middle", cls="dg-tm"))
for rx_ in [360, 420]:
    b.append(rect(rx_ - 12, 226, 9, 22, "dg-box", r=2)); b.append(rect(rx_ + 3, 226, 9, 22, "dg-box", r=2))
    b.append(f'<circle class="dg-s2-fill" cx="{rx_}" cy="{222}" r="2.8"/>')
    b.append(arrow(rx_, 236, rx_, 270, "dg-s1", w=1.8, head=7))
b.append(txt(432, 266, "ions in", 11, "start"))
b.append(txt(620, 202, "synaptic cleft", 12, "start", cls="dg-tm"))
# action potential arrow
b.append(arrow(380, -10 + 14, 380, 18, "dg-ln", w=1.6))
# numbered steps
steps = [(612, 60, "1  a spike arrives down the axon"),
         (612, 82, "2  voltage-gated Ca²⁺ channels open"),
         (612, 104, "3  Ca²⁺ makes vesicles fuse and"),
         (628, 122, "release transmitter (exocytosis)"),
         (612, 144, "4  transmitter diffuses across"),
         (612, 232, "5  it binds receptors"),
         (612, 254, "6  channels open: postsynaptic"),
         (628, 272, "current flows"),
         (612, 300, "7  vesicle membrane is recycled")]
for x, y, s in steps: b.append(txt(x, y, s, 12))
b.append(txt(20, 100, "inside the", 12, cls="dg-tm")); b.append(txt(20, 116, "presynaptic", 12, cls="dg-tm")); b.append(txt(20, 132, "neuron", 12, cls="dg-tm"))
b.append(txt(20, 262, "inside the", 12, cls="dg-tm")); b.append(txt(20, 278, "postsynaptic", 12, cls="dg-tm")); b.append(txt(20, 294, "neuron", 12, cls="dg-tm"))
svg("l5-1-synapse", 860, 312, "".join(b),
    "Chemical synapse: presynaptic terminal with vesicles of transmitter, calcium channels, a vesicle fusing and releasing transmitter into the cleft, "
    "and receptors on the postsynaptic membrane letting ions in. Seven numbered steps.")
