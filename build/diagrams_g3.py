"""Hand-built diagrams for guide 3."""
import sys; sys.path.insert(0, "/home/claude/tools")
from diaglib import *
SUP = {"1": "¹", "2": "²", "N": "ᴺ"}
def bank(name, inp, filt_lbl, filt_sub, alt, out_lbl="û"):
    b = []; ys = [50, 110, 210]; labels = ["1", "2", "N"]
    b.append(txt(16, 135, inp, 14, italic=True)); b.append(line(70, 130, 96, 130))
    b.append(line(96, ys[0], 96, ys[-1]))
    for y, l in zip(ys, labels):
        b.append(arrow(96, y, 130, y))
        b.append(rect(134, y - 20, 140, 40)); b.append(txt(204, y + 5, f"{filt_lbl}^{l}" if False else filt_lbl.replace("#", SUP[l]), 13, "middle"))
        b.append(arrow(278, y, 318, y)); b.append(txt(298, y - 8, "v" + SUP[l], 12, "middle", cls="dg-tm"))
        b.append(rect(322, y - 20, 120, 40)); b.append(txt(382, y + 5, f"IAF neuron {l}", 12.5, "middle"))
        b.append(arrow(446, y, 486, y))
        for k, dx in enumerate([0, 9, 15, 27, 33, 44]):
            b.append(line(494 + dx + (3 if l == "2" else 0) * k, y - 9, 494 + dx + (3 if l == "2" else 0) * k, y + 9, "dg-s2", w=1.8))
    b.append(txt(204, 166, "⋮", 18, "middle")); b.append(txt(382, 166, "⋮", 18, "middle"))
    b.append(txt(204, 250, filt_sub, 11.5, "middle", cls="dg-tm"))
    b.append(line(566, ys[0], 590, ys[0])); b.append(line(566, ys[1], 590, ys[1])); b.append(line(566, ys[2], 590, ys[2]))
    b.append(line(590, ys[0], 590, ys[2])); b.append(arrow(590, 130, 618, 130))
    b.append(rect(622, 100, 150, 60)); b.append(txt(697, 126, "one decoder,", 12.5, "middle")); b.append(txt(697, 144, "all spike trains", 12.5, "middle"))
    b.append(arrow(776, 130, 806, 130)); b.append(txt(812, 135, out_lbl, 14, italic=True))
    svg(name, 840, 262, "".join(b), alt)
bank("l8-0-bank", "u(t)", "filter h#", "e.g. cochlear bandpass filters", "One sound u feeds N filters, each followed by an IAF neuron; one decoder reads all N spike trains and rebuilds u.")
bank("l9-0-bank", "u(x,y,t)", "receptive field h#", "space-time filters: retina to dendrites", "One video feeds N receptive fields, each collapsing it to one time signal for an IAF neuron; one decoder reads all spike trains and rebuilds the video.")
