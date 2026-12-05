"""Figure helpers for guide 5 and the practice sheet: theme-adaptive inline SVG (colours become CSS vars).

Same conventions as figlib.py (sentinel colours replaced by var(--ink), var(--s1), ...), but writes to
build/_out/figs and has no Hodgkin-Huxley side effects.
"""
import io, os, re
import matplotlib
matplotlib.use("svg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_out", "figs")
os.makedirs(OUT, exist_ok=True)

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
    "axes.titlelocation": "left", "legend.frameon": False,
})


def save(fig, name, alt):
    buf = io.StringIO(); fig.savefig(buf, format="svg", bbox_inches="tight"); plt.close(fig)
    s = buf.getvalue()
    s = s[s.find("<svg"):]
    for k, v in SUB.items():
        s = s.replace(k, v)
    sup = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
    s = re.sub(r"\$\\mathdefault\{10\^\{(-?\d+)\}\}\$", lambda m: "10" + m.group(1).translate(sup), s)
    s = re.sub(r"\$\\mathdefault\{([^}]*)\}\$", r"\1", s)
    assert "$" not in s, (name, "mathtext left in SVG")
    left = re.findall(r"#[0-9a-fA-F]{6}", s)
    assert not left, (name, set(left))
    s = re.sub(r'<svg ', f'<svg role="img" aria-label="{alt}" ', s, count=1)
    s = re.sub(r'\s(width|height)="[0-9.]+pt"', "", s, count=2)
    s = re.sub(r"<metadata>.*?</metadata>", "", s, flags=re.S)
    open(f"{OUT}/{name}.svg", "w").write(s)
    print(name, len(s))


def contour_rf(ax, X, Y, Z, n=6):
    """Positive lobes solid (s1), negative lobes dashed (s2): a vector, theme-adaptive picture of a field."""
    import numpy as np
    m = float(np.max(np.abs(Z))) or 1.0
    lv = np.linspace(0, m, n + 1)[1:]
    ax.contour(X, Y, Z, levels=lv, colors=S1, linewidths=1.2)
    ax.contour(X, Y, Z, levels=-lv[::-1], colors=S2, linewidths=1.2, linestyles="dashed")
    ax.grid(False)
