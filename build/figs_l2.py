"""Figures for guide 1, Lecture 2 cards. Simulated from the models themselves.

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

OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/figs"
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

# ---------- Fig L2.3: voltage clamp, n(t) and g_K(t) ----------
t = np.linspace(-2, 12, 1401)
Vcs, cols = [20, 50, 90], [S1, S2, S3]
fig, axs = plt.subplots(3, 1, figsize=(6.6, 6.4), sharex=True,
                        gridspec_kw=dict(height_ratios=[0.7, 1, 1], hspace=0.35))
n0 = inf(an, bn, 0)
for Vc, c in zip(Vcs, cols):
    ninf, tau = inf(an, bn, Vc), 1 / (an(Vc) + bn(Vc))
    n = np.where(t < 0, n0, ninf + (n0 - ninf) * np.exp(-np.clip(t, 0, None) / tau))
    V = np.where(t < 0, 0, Vc)
    axs[0].plot(t, V, color=c); label_end(axs[0], t, V, f"{Vc} mV", c)
    axs[1].plot(t, n, color=c); label_end(axs[1], t, n, f"n → {ninf:.2f}", c)
    g = gK * n**4
    axs[2].plot(t, g, color=c); label_end(axs[2], t, g, f"{g[-1]:.0f}", c)
axs[0].set_title("a  Clamp: hold V at 0, then step it and keep it there")
axs[0].set_ylabel("V (mV)")
axs[1].set_title("b  Open fraction n(t): a plain exponential, no delay")
axs[1].set_ylabel("n")
axs[2].set_title("c  Conductance g_K = 36·n⁴: starts flat, S-shaped")
axs[2].set_ylabel("g_K (mS/cm²)"); axs[2].set_xlabel("time after the step (ms)")
for a in axs: a.set_xlim(-2, 12)
save(fig, "l2-3-clamp", "Voltage clamp steps to 20, 50 and 90 mV; n(t) relaxes exponentially; g_K = 36 n^4 rises with an S-shaped delay")

# ---------- Fig L2.4: graded vs action potential, and the gates during a spike ----------
def pulse(amp, t0=1.0, w=0.5):
    return lambda tt: amp if t0 <= tt < t0 + w else 0.0
tt = np.linspace(0, 20, 4001)
sm = solve_ivp(hh, (0, 20), y_rest, args=(pulse(8),), t_eval=tt, max_step=0.01)
bg = solve_ivp(hh, (0, 20), y_rest, args=(pulse(30),), t_eval=tt, max_step=0.01)
print("peak small", sm.y[0].max(), "peak big", bg.y[0].max(), "min big", bg.y[0].min())
fig, axs = plt.subplots(2, 1, figsize=(6.6, 5.4), sharex=True, gridspec_kw=dict(hspace=0.35))
axs[0].plot(tt, bg.y[0], color=S1); axs[0].plot(tt, sm.y[0], color=S2)
ib = np.argmax(bg.y[0]); axs[0].annotate("big kick: action potential\n(all-or-none)", (tt[ib], bg.y[0][ib]),
                                         xytext=(18, -8), textcoords="offset points", fontsize=10.5, va="top")
isml = np.argmax(sm.y[0]); axs[0].annotate("small kick: graded response,\nfades back to rest", (tt[isml] + 1.5, sm.y[0][isml]),
                                           xytext=(9, 40), textcoords="data", fontsize=10.5,
                                           arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
iu = np.argmin(bg.y[0]); axs[0].annotate("undershoot below rest", (tt[iu] + 0.6, bg.y[0][iu]), xytext=(9, 14),
                                         textcoords="data", fontsize=10.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].axhline(ENa, color=MUTED, lw=0.8, ls=(0, (4, 3))); axs[0].text(19.8, ENa - 3, "E_Na = 120", ha="right", va="top", fontsize=9.5, color=INK)
axs[0].axhline(EK, color=MUTED, lw=0.8, ls=(0, (4, 3))); axs[0].text(19.8, EK - 2, "E_K = −12", ha="right", va="top", fontsize=9.5, color=INK)
axs[0].set_ylim(-26, 128)
axs[0].set_title("a  Voltage after a 0.5 ms current pulse at t = 1 ms"); axs[0].set_ylabel("V (mV, rest = 0)")
for k, (nm, c) in enumerate([("m (Na⁺ opens, fast)", S1), ("h (Na⁺ closes, slow)", S2), ("n (K⁺ opens, slow)", S3)]):
    axs[1].plot(tt, bg.y[k + 1], color=c)
    label_end(axs[1], tt, bg.y[k + 1], nm, c)
axs[1].set_title("b  The three gates during the action potential"); axs[1].set_ylabel("open fraction")
axs[1].set_xlabel("time (ms)"); axs[1].set_xlim(0, 20)
save(fig, "l2-4-spike", "Hodgkin-Huxley voltage for a small and a large current pulse, and the m, h, n gates during the spike")

# ---------- Fig L2.5: linear oscillator vs Hodgkin-Huxley limit cycle ----------
fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.7), gridspec_kw=dict(wspace=0.35))
th = np.linspace(0, 2 * np.pi, 400)
for r, c, lab, off in [(0.5, S1, "start at 0.5", (-0.2, 0.9)), (3.0, S2, "start at 3.0", (2.4, 3.15))]:
    axs[0].plot(r * np.cos(th), -r * np.sin(th), color=c)
    axs[0].plot([r], [0], "o", ms=6, color=c)
    axs[0].annotate(lab, (r, 0), xytext=off, textcoords="data", fontsize=10.5,
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].set_aspect("equal"); axs[0].set_xlim(-3.6, 4.6); axs[0].set_ylim(-3.6, 3.6)
axs[0].set_title("a  Linear oscillator x'' + x = 0")
axs[0].set_xlabel("x"); axs[0].set_ylabel("x'")

def red(tt, y, I=10.0):
    V, n = y; m = inf(am, bm, V)
    return [(I - gNa*m**3*(1-n)*(V-ENa) - gK*n**4*(V-EK) - gL*(V-EL))/Cm, an(V)*(1-n) - bn(V)*n]
VV, NN = np.meshgrid(np.linspace(-25, 125, 600), np.linspace(0.2, 0.9, 400))
mI = np.vectorize(lambda v: inf(am, bm, v))(VV)
dV = 10.0 - gNa*mI**3*(1-NN)*(VV-ENa) - gK*NN**4*(VV-EK) - gL*(VV-EL)
axs[1].contour(VV, NN, dV, levels=[0], colors=[INK], linewidths=1.1, linestyles=[(0, (5, 3))])
vline = np.linspace(-25, 125, 400)
axs[1].plot(vline, [inf(an, bn, v) for v in vline], color=MUTED, lw=1.1, ls=(0, (1.5, 2)))
axs[1].text(113, 0.27, "dV/dt = 0", fontsize=9.5, ha="right")
axs[1].text(58, 0.885, "dn/dt = 0", fontsize=9.5)
for y0, c, lab, off, lw in [([0.0, inf(an, bn, 0)], S1, "start at rest", (6, -14), 2.6), ([45.0, 0.58], S2, "start inside the loop", (0, -17), 1.3)]:
    sol = solve_ivp(red, (0, 80), y0, max_step=0.02)
    axs[1].plot(sol.y[0], sol.y[1], color=c, lw=lw)
    axs[1].plot([y0[0]], [y0[1]], "o", ms=6, color=c)
    axs[1].annotate(lab, (y0[0], y0[1]), xytext=off, textcoords="offset points", fontsize=10.5, ha="left" if lab.endswith("rest") else "center")
axs[1].set_xlim(-25, 125); axs[1].set_ylim(0.2, 0.92)
axs[1].set_title("b  Reduced Hodgkin-Huxley, constant input")
axs[1].set_xlabel("V (mV)"); axs[1].set_ylabel("n  (and h = 1 − n)")
save(fig, "l2-5-limitcycle", "Left: linear oscillator orbits whose size depends on the start. Right: reduced Hodgkin-Huxley phase plane with both nullclines; trajectories from two starts converge to one loop")

# ---------- Fig L2.3b: steady states and time constants vs V (cf. slide 46) ----------
vv = np.linspace(-40, 120, 500)
fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.5), gridspec_kw=dict(wspace=0.38))
for (a_, b_, nm, c) in [(am, bm, "m", S1), (ah, bh, "h", S2), (an, bn, "n", S3)]:
    A = np.array([a_(v) for v in vv]); B = np.array([b_(v) for v in vv])
    axs[0].plot(vv, A/(A+B), color=c); axs[1].plot(vv, 1/(A+B), color=c)
    xl = {"m": 100, "h": 35, "n": 100}[nm]; yl = a_(xl)/(a_(xl)+b_(xl))
    axs[0].plot([xl], [yl], "o", ms=4, color=c)
    axs[0].annotate(nm + "∞", (xl, yl), xytext={"m": (0, 7), "h": (2, 7), "n": (0, -16)}[nm], textcoords="offset points",
                    fontsize=10.5, ha="center" if nm != "h" else "left")
    i = np.argmax(1/(A+B)); axs[1].annotate("τ" + nm, (vv[i], (1/(A+B))[i]), xytext=(4, 4), textcoords="offset points", fontsize=10.5)
axs[0].axvline(0, color=MUTED, lw=0.8, ls=(0, (4, 3))); axs[0].text(-3, 1.02, "rest", fontsize=9.5, ha="right")
axs[0].set_title("a  Where each gate is heading"); axs[0].set_xlabel("V (mV, rest = 0)"); axs[0].set_ylabel("steady-state open fraction")
axs[1].set_title("b  How fast it gets there"); axs[1].set_xlabel("V (mV, rest = 0)"); axs[1].set_ylabel("time constant (ms)")
axs[0].set_xlim(-40, 120); axs[0].set_ylim(-0.03, 1.08)
save(fig, "l2-3-gates", "Steady-state open fractions m, h, n infinity and time constants tau m, h, n versus membrane voltage")
