"""Shared figure setup (style, export, Hodgkin-Huxley model) for the study-guide figures.

Hodgkin-Huxley 1952 squid-axon model, rest at 0 mV (the convention of Lectures 2-4),
standard rate functions and constants: gNa=120, gK=36, gL=0.3 mS/cm^2, C=1 uF/cm^2,
ENa=120, EK=-12, EL=10.6 mV (book chapter 2, eqs 2.4-2.6). Output: theme-adaptive inline SVG (colours become CSS vars).
"""
import io, re, sys
import numpy as np
from scipy.integrate import solve_ivp
import matplotlib
matplotlib.use("svg")
import matplotlib.pyplot as plt

OUT = "/home/claude/work/figs"
import os; os.makedirs(OUT, exist_ok=True)

# sentinel colours -> CSS variables after export
INK, MUTED, RULE, S1, S2, S3 = "#010101", "#020202", "#030303", "#040404", "#050505", "#060606"
SUB = {INK: "var(--ink)", MUTED: "var(--muted)", RULE: "var(--rule)",
       S1: "var(--s1)", S2: "var(--s2)", S3: "var(--s3)"}

plt.rcParams.update({
    "svg.fonttype": "none", "font.size": 11, "font.family": "sans-serif",
    "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
    "xtick.labelcolor": INK, "ytick.labelcolor": INK, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.8,
    "axes.grid": True, "grid.color": RULE, "grid.linewidth": 0.6,
    "lines.linewidth": 2, "figure.facecolor": "none", "axes.facecolor": "none",
    "savefig.facecolor": "none", "axes.titlesize": 11, "axes.titleweight": "bold",
    "axes.titlelocation": "left",
})

def save(fig, name, alt):
    buf = io.StringIO(); fig.savefig(buf, format="svg", bbox_inches="tight"); plt.close(fig)
    s = buf.getvalue()
    s = s[s.find("<svg"):]
    for k, v in SUB.items():
        s = s.replace(k, v)
    left = re.findall(r"#[0-9a-fA-F]{6}", s)
    assert not left, (name, set(left))
    s = re.sub(r'<svg ', f'<svg role="img" aria-label="{alt}" ', s, count=1)
    s = re.sub(r'\s(width|height)="[0-9.]+pt"', "", s, count=2)
    s = re.sub(r"<metadata>.*?</metadata>", "", s, flags=re.S)
    open(f"{OUT}/{name}.svg", "w").write(s)
    print(name, len(s))

def label_end(ax, x, y, text, color, dy=0, dx=2):
    ax.annotate(text, (x[-1], y[-1]), xytext=(dx, dy), textcoords="offset points",
                color=INK, va="center", fontsize=10.5,
                bbox=dict(boxstyle="round,pad=0.15", fc="none", ec="none"))
    ax.plot([x[-1]], [y[-1]], "o", ms=4, color=color)

# ---------- Hodgkin-Huxley (rest = 0 mV) ----------
def an(V): return 0.01 * (10 - V) / np.expm1((10 - V) / 10) if abs(10 - V) > 1e-7 else 0.1
def bn(V): return 0.125 * np.exp(-V / 80)
def am(V): return 0.1 * (25 - V) / np.expm1((25 - V) / 10) if abs(25 - V) > 1e-7 else 1.0
def bm(V): return 4 * np.exp(-V / 18)
def ah(V): return 0.07 * np.exp(-V / 20)
def bh(V): return 1 / (np.exp((30 - V) / 10) + 1)
gNa, gK, gL, ENa, EK, EL, Cm = 120., 36., 0.3, 120., -12., 10.6, 1.
def inf(a, b, V): return a(V) / (a(V) + b(V))

def hh(t, y, I):
    V, m, h, n = y
    INa = gNa * m**3 * h * (V - ENa); IK = gK * n**4 * (V - EK); IL = gL * (V - EL)
    return [(I(t) - INa - IK - IL) / Cm,
            am(V) * (1 - m) - bm(V) * m, ah(V) * (1 - h) - bh(V) * h, an(V) * (1 - n) - bn(V) * n]
y_rest = [0.0, inf(am, bm, 0), inf(ah, bh, 0), inf(an, bn, 0)]


_SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
def sci(x):
    """3.2e-07 -> '3×10⁻⁷' (one significant digit)."""
    m_, e_ = f"{x:.0e}".split("e"); return f"{m_}×10{str(int(e_)).translate(_SUP)}"
