"""Figures for guide 1, Lecture 4. LIF with the slides' parameters (R = 5, C = 0.01, b = 1, delta = 4; times in s,
plotted in ms). HH with book ch. 2 constants, rest = 0 mV, I = 10 uA/cm^2."""
import sys; sys.path.insert(0, "/home/claude/tools")
from figlib import *
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
import numpy as np

# ---------- L4.1: ASDM ----------
bA, dA, TuA = 1.0, 5.0, 60.0
uA = lambda t: 0.5 * np.sin(2 * np.pi * t / TuA)
dt = 0.001; tA = np.arange(0, 120, dt); y = -dA; z = -bA; Y = []; Z = []; sw = []
for t_ in tA:
    y += (uA(t_) - z) * dt
    if z < 0 and y >= dA: z = bA; sw.append(t_)
    elif z > 0 and y <= -dA: z = -bA; sw.append(t_)
    Y.append(y); Z.append(z)
fig, axs = plt.subplots(3, 1, figsize=(7.2, 5.4), sharex=True, gridspec_kw=dict(height_ratios=[0.7, 1, 0.6], hspace=0.5))
axs[0].plot(tA, uA(tA), color=S1); axs[0].set_title("a  Input u(t), never larger than the bias b = 1"); axs[0].set_ylabel("u")
axs[1].plot(tA, Y, color=S2); axs[1].axhline(dA, color=MUTED, lw=0.8, ls=(0, (4, 3))); axs[1].axhline(-dA, color=MUTED, lw=0.8, ls=(0, (4, 3)))
axs[1].text(119, dA + 0.4, "+δ", ha="right", fontsize=10); axs[1].text(119, -dA - 0.4, "−δ", ha="right", va="top", fontsize=10)
axs[1].set_title("b  Integrator y: ramps up to +δ, then down to −δ, and so on"); axs[1].set_ylabel("y"); axs[1].set_ylim(-6.8, 6.8)
axs[2].plot(tA, Z, color=S3); axs[2].set_title("c  Trigger output z = ±b: it flips at every threshold crossing (the spike times)")
axs[2].set_ylabel("z"); axs[2].set_xlabel("time (ms)"); axs[2].set_yticks([-1, 1]); axs[2].set_xlim(0, 120)
for s_ in sw:
    for a_ in axs: a_.axvline(s_, color=RULE, lw=0.9, zorder=0)
save(fig, "l4-1-asdm", "Asynchronous sigma-delta modulator: input, integrator ramping between plus and minus delta, and trigger output flipping at each crossing")
print("ASDM switches", len(sw), "intervals", np.round(np.diff(sw)[:5], 2))

# ---------- LIF helpers (seconds) ----------
R, C, b, dl = 5.0, 0.01, 1.0, 4.0
RC = R * C; T = RC * np.log(R * b / (R * b - dl))
Vo = lambda t: R * b * (1 - np.exp(-t / RC))
print("LIF period ms", T * 1000)

# ---------- L4.2: LIF voltage ----------
fig, ax = plt.subplots(figsize=(7.2, 3.4))
tt = np.linspace(0, 0.25, 5001)
for bb, c, lab in [(1.0, S1, "b = 1: fires"), (0.7, S2, "b = 0.7: never fires")]:
    V = np.zeros_like(tt); v = 0.0; h = tt[1] - tt[0]
    for j in range(1, len(tt)):
        v += h * (bb - v / R) / C
        if v >= dl: v = 0.0
        V[j] = v
    ax.plot(tt * 1000, V, color=c)
    ax.annotate(lab, (tt[-1] * 1000, V[-1] if bb != 1 else 4.0), xytext=(6, 0), textcoords="offset points", fontsize=10, va="center")
ax.axhline(dl, color=MUTED, lw=0.8, ls=(0, (4, 3))); ax.text(2, dl + 0.08, "threshold δ = 4", fontsize=9.5)
ax.set_ylim(0, 4.9); ax.set_xlim(0, 250); ax.set_xlabel("time (ms)"); ax.set_ylabel("V (V)")
ax.set_title("Leaky integrate-and-fire with constant input b (R = 5, C = 0.01, RC = 50 ms)")
save(fig, "l4-2-lif", "LIF voltage with b = 1, charging to threshold and resetting every 80.5 ms, and with b = 0.7, levelling off below threshold")

# ---------- L4.3: PRC ----------
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.6), gridspec_kw=dict(wspace=0.32))
th, v = 0.030, 0.5
PRC = lambda th, v: RC * np.log(R * b / (R * b - v * np.exp(th / RC)))
p = PRC(th, v); Tp = T - p
t1 = np.linspace(0, T, 600); axs[0].plot(t1 * 1000, Vo(t1), color=S2, lw=1.4)
t2 = np.linspace(0, th, 200); t3 = np.linspace(th, Tp, 400)
axs[0].plot(t2 * 1000, Vo(t2), color=S1, lw=2.2)
axs[0].plot(t3 * 1000, Vo(t3 + p), color=S1, lw=2.2); axs[0].plot([th * 1000] * 2, [Vo(th), Vo(th) + v], color=S1, lw=2.2)
axs[0].axhline(dl, color=MUTED, lw=0.8, ls=(0, (4, 3)))
axs[0].annotate("", xy=(Tp * 1000, dl + 0.25), xytext=(T * 1000, dl + 0.25), arrowprops=dict(arrowstyle="->", color=INK, lw=1.2))
axs[0].text((Tp + T) / 2 * 1000, dl + 0.38, f"advance = PRC = {p*1000:.1f} ms", ha="center", fontsize=9.5)
axs[0].annotate(f"kick v = {v} at θ = 30 ms", (th * 1000, Vo(th) + v / 2), xytext=(36, 1.0), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].annotate("no kick", (70, Vo(0.070)), xytext=(52, 2.2), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].set_ylim(0, 4.8); axs[0].set_xlim(0, 90)
axs[0].set_title("a  A kick is a jump forward along the curve"); axs[0].set_xlabel("time since last spike (ms)"); axs[0].set_ylabel("V (V)")
for vv, c in [(0.1, S1), (0.3, S2), (0.5, S3)]:
    thmax = -RC * np.log(1 - (dl - vv) / (R * b))
    ths = np.linspace(0, thmax, 300); axs[1].plot(ths * 1000, PRC(ths, vv) * 1000, color=c)
    axs[1].plot([thmax * 1000], [PRC(thmax, vv) * 1000], "o", ms=5, color=c)
    axs[1].annotate(f"v = {vv}", (thmax * 1000, PRC(thmax, vv) * 1000), xytext=(-8, -4), textcoords="offset points", fontsize=10, ha="right", va="top")
axs[1].set_title("b  PRC(θ): later kicks move the spike more"); axs[1].set_xlabel("kick time θ (ms)"); axs[1].set_ylabel("spike advance (ms)")
axs[1].set_xlim(0, 85)
save(fig, "l4-3-prc", "Left: LIF orbit and the orbit after a kick, which is the same curve shifted; the spike comes early by the PRC. Right: PRC against kick time for three kick sizes")
print("PRC at 30ms v=.5 ms", p * 1000)

# ---------- L4.4: PSP ----------
uP = lambda s: 0.3 * np.sin(2 * np.pi * s / 0.030)  # current, s in seconds
def U(t):
    s = np.linspace(0, t, 4001); return np.trapezoid(uP(s) * np.exp(s / RC), s)
def tau(t): return RC * np.log(R * C * b / (R * C * b - U(t)))
ts = np.linspace(0, 0.060, 241); taus = np.array([tau(t) for t in ts])
def sim_cut(tc):
    f = lambda t, V: [((uP(t) if t < tc else 0.0) + b - V[0] / R) / C]
    ev = lambda t, V: V[0] - dl; ev.terminal = True; ev.direction = 1
    s = solve_ivp(f, (0, 0.2), [0.0], events=ev, max_step=1e-5, rtol=1e-10, atol=1e-12)
    return T - s.t_events[0][0]
cuts = [0.010, 0.020, 0.030, 0.040, 0.050]
meas = [sim_cut(tc) for tc in cuts]
print("PSP check (ms)", [(round(tc*1000), round(m*1000, 4), round(tau(tc)*1000, 4)) for tc, m in zip(cuts, meas)])
fig, axs = plt.subplots(2, 1, figsize=(7.2, 4.8), sharex=True, gridspec_kw=dict(hspace=0.45))
axs[0].plot(ts * 1000, uP(ts), color=S1); axs[0].set_title("a  Stimulus current u, switched on at the last spike"); axs[0].set_ylabel("u")
axs[1].plot(ts * 1000, taus * 1000, color=S2, label="formula")
axs[1].plot(np.array(cuts) * 1000, np.array(meas) * 1000, "o", ms=7, color=INK, mfc="none", mew=1.5)
axs[1].annotate("simulated: stimulus cut here,\nthen bias only to the spike", (cuts[2] * 1000, meas[2] * 1000), xytext=(1.5, -3.0), fontsize=9.5,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[1].set_title("b  Phase shift τ(t): how far the next spike has moved so far"); axs[1].set_ylabel("τ (ms)"); axs[1].set_xlabel("time since last spike (ms)")
axs[1].set_xlim(0, 60)
save(fig, "l4-4-psp", "Stimulus and the accumulated phase shift tau(t) from the formula, with simulated values at five cut-off times")

# ---------- HH limit cycle, iPRC by direct perturbation ----------
I0 = 10.0
f = lambda t, y: hh(t, y, lambda _: I0)
warm = solve_ivp(f, (0, 300), y_rest, max_step=0.01, rtol=1e-9, atol=1e-9, dense_output=True)
tw = np.arange(250, 300, 0.001); Vw = warm.sol(tw)[0]
k = np.where((Vw[1:-1] > Vw[:-2]) & (Vw[1:-1] >= Vw[2:]) & (Vw[1:-1] > 50))[0][0] + 1
y0 = warm.sol(tw[k])  # state at a spike peak
cyc = solve_ivp(f, (0, 80), y0, max_step=0.005, rtol=1e-10, atol=1e-10, dense_output=True)
tc_ = np.arange(0, 80, 0.0005); Vc = cyc.sol(tc_)[0]
pk = tc_[1:-1][(Vc[1:-1] > Vc[:-2]) & (Vc[1:-1] >= Vc[2:]) & (Vc[1:-1] > 50)]
T0 = np.mean(np.diff(pk)); print("HH period", T0, pk[:3])
def peaks_of(sol, t0, t1):
    t_ = np.arange(t0, t1, 0.0005); V_ = sol.sol(t_)[0]
    m = (V_[1:-1] > V_[:-2]) & (V_[1:-1] >= V_[2:]) & (V_[1:-1] > 50); return t_[1:-1][m]
dv = 0.2
thetas = np.linspace(0, T0, 73)[:-1]
import os
CACHE = "/home/claude/work/hh_iprc.npy"
psi = [] if not os.path.exists(CACHE) else None
for thv in (thetas if psi is not None else []):
    s0 = cyc.sol(thv).copy(); s0[0] += dv
    sp = solve_ivp(f, (thv, thv + 4 * T0), s0, max_step=0.005, rtol=1e-10, atol=1e-10, dense_output=True)
    pp = peaks_of(sp, thv + 0.5, thv + 4 * T0)
    ref = [q for q in np.arange(1, 6) * T0 if q > thv + 0.5][:len(pp)]
    adv = np.array(ref[-2:]) - pp[len(ref) - 2:len(ref)]
    psi.append(np.mean(adv) / dv)
if psi is None: thetas, psi = np.load(CACHE)
else:
    psi = np.array(psi); np.save(CACHE, np.vstack([thetas, psi]))
print("HH iPRC min/max ms/mV", psi.min(), psi.max(), "at", thetas[psi.argmin()], thetas[psi.argmax()])

# ---------- L4.5: iPRC ----------
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.6), gridspec_kw=dict(wspace=0.36))
ths = np.linspace(0, T, 400)
axs[0].plot(ths * 1000, C / b * np.exp(ths / RC) * 1000, color=INK, lw=2.4)
for vv, c in [(0.5, S2), (0.1, S1)]:
    thmax = -RC * np.log(1 - (dl - vv) / (R * b)); t_ = np.linspace(0, thmax, 300)
    axs[0].plot(t_ * 1000, PRC(t_, vv) / vv * 1000, color=c, lw=1.5, label=f"PRC / v,  v = {vv}")
axs[0].lines[0].set_label("iPRC  ψ = (C/b)·exp(θ/RC)")
axs[0].legend(frameon=False, loc="upper left", fontsize=9.5)
axs[0].set_ylim(0, 70)
axs[0].set_title("a  LIF: the PRC per unit kick → the iPRC"); axs[0].set_xlabel("phase θ (ms)"); axs[0].set_ylabel("ms of advance per volt")
axs[1].plot(thetas, psi, color=S1, lw=2); axs[1].axhline(0, color=MUTED, lw=0.8)
axs[1].set_title("b  Hodgkin-Huxley iPRC, measured by kicking it"); axs[1].set_xlabel("phase θ since the spike (ms)"); axs[1].set_ylabel("ms of advance per mV")
i_min = psi.argmin(); i_max = psi.argmax()
axs[1].annotate("kick here delays\nthe next spike", (thetas[i_min], psi[i_min]), xytext=(0.4, -0.17), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[1].annotate("kick here\nadvances it", (thetas[i_max] - 0.6, psi[i_max] * 0.9), xytext=(5.6, 0.3), fontsize=9.5, ha="left", arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[1].set_xlim(0, T0)
save(fig, "l4-5-iprc", "Left: LIF PRC divided by kick size converges to the iPRC as the kick shrinks. Right: Hodgkin-Huxley iPRC measured by small voltage kicks, negative early in the cycle and positive late")

# ---------- L4.6: PIF prediction for HH with additive input ----------
from scipy.interpolate import interp1d
psi_f = interp1d(np.concatenate([thetas, [T0]]), np.concatenate([psi, [psi[0]]]))
Tu6 = 50.0
fig, axs = plt.subplots(2, 1, figsize=(7.2, 5.0), sharex=True, gridspec_kw=dict(hspace=0.5))
summary = []
for ax, A, c in [(axs[0], 0.5, S1), (axs[1], 3.0, S2)]:
    ua = lambda t, A=A: A * np.sin(2 * np.pi * t / Tu6)
    fa = lambda t, y: np.array(hh(t, y, lambda _: I0)) + np.array([ua(t), 0, 0, 0])
    sol = solve_ivp(fa, (0, 150), y0, max_step=0.005, rtol=1e-10, atol=1e-10, dense_output=True)
    th_ = peaks_of(sol, 0.5, 150); tk_ = np.concatenate([[0.0], th_])
    errs = []; pred = []
    for kk in range(len(tk_) - 1):
        a0 = tk_[kk]
        g = lambda t: (t - a0) + np.trapezoid(psi_f(np.clip(np.linspace(a0, t, 600) - a0, 0, T0)) * ua(np.linspace(a0, t, 600)), np.linspace(a0, t, 600)) - T0
        tp = brentq(g, a0 + 0.3 * T0, a0 + 2.0 * T0); pred.append(tp); errs.append(tp - tk_[kk + 1])
    shift = np.mean(np.abs(np.diff(tk_) - T0))
    summary.append((A, shift, np.mean(np.abs(errs)), np.max(np.abs(errs))))
    tt6 = np.arange(0, 150, 0.01)
    ax.plot(tt6, sol.sol(tt6)[0], color=c, lw=1.2)
    ax.plot(th_, [108] * len(th_), "v", ms=6, color=c)
    ax.plot(pred, [-18] * len(pred), "^", ms=6, color=INK, mfc="none", mew=1.3)
    ax.set_ylim(-26, 118)
    ax.set_title(f"{'a' if A < 1 else 'b'}  Additive input amplitude {A} mV/ms: mean spike shift {shift:.2f} ms, PIF error {np.mean(np.abs(errs)):.3f} ms")
    ax.set_ylabel("V (mV)")
axs[1].set_xlabel("time (ms)"); axs[1].set_xlim(0, 150)
from matplotlib.lines import Line2D
fig.legend(handles=[Line2D([], [], ls="", marker="v", ms=6, color=INK, label="Hodgkin-Huxley spike (actual)"),
                    Line2D([], [], ls="", marker="^", ms=6, color=INK, mfc="none", mew=1.3, label="reduced PIF prediction")],
           loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.04), fontsize=9.5)
save(fig, "l4-6-pif", "Hodgkin-Huxley with additive sinusoidal input at two amplitudes: actual spike times and the reduced PIF predictions from the iPRC")
print("PIF summary (A, mean shift, mean err, max err):", [tuple(round(x, 4) for x in s) for s in summary])
