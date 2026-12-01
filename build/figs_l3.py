"""Figures for guide 1, Lecture 3. Computed from the models (book ch. 3-4; HH with book ch. 2 constants, rest = 0 mV)."""
import sys; sys.path.insert(0, "/home/claude/tools")
from figlib import *
from scipy.integrate import solve_ivp

# ---------- L3.1: the potassium channel is a memconductance (pinched loops) ----------
fig, axs = plt.subplots(1, 3, figsize=(8.4, 3.0), gridspec_kw=dict(wspace=0.42))
A = 60
for ax, T, c in zip(axs, [50, 10, 2], [S1, S2, S3]):
    V = lambda t, T=T: EK + A * np.sin(2 * np.pi * t / T)
    s = solve_ivp(lambda t, n: [an(V(t)) * (1 - n[0]) - bn(V(t)) * n[0]], (0, 8 * T), [inf(an, bn, 0)],
                  max_step=T / 400, dense_output=True)
    tt = np.linspace(6 * T, 8 * T, 1200); n = s.sol(tt)[0]; u = A * np.sin(2 * np.pi * tt / T)
    ax.plot(u, gK * n**4 * u, color=c, lw=1.8)
    ax.plot([0], [0], "o", ms=5, color=INK)
    ax.set_title(f"period {T} ms")
    ax.set_xlabel("u = V − E_K (mV)")
    ax.set_xticks([-60, 0, 60])
axs[0].set_ylabel("I_K (µA/cm²)")
axs[0].annotate("pinched at 0:\nno voltage, no current", (0, 0), xytext=(-58, 560), textcoords="data", fontsize=9.5,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
save(fig, "l3-1-kloops", "Potassium current against the voltage across the channel for sinusoidal drive at periods 50, 10 and 2 ms: loops pinched at the origin that thin out as the drive gets faster")

# ---------- L3.2: ideal memristor, slide example I ----------
r, x0, beta = 160.0, 0.1, 0.01
M0 = x0 + (1 - x0) * r
t = np.linspace(0, 4, 4001)
u = np.sin(np.pi * t); phi = (1 - np.cos(np.pi * t)) / np.pi
Mt = np.sqrt(M0**2 - 2 * (r - 1) / beta * phi); i = u / Mt
q = beta / (r - 1) * (M0 - Mt)
fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.4), gridspec_kw=dict(wspace=0.4))
axs[0].plot(u, i * 1000, color=S1)
axs[0].set_title("a  Current against voltage: a loop"); axs[0].set_xlabel("voltage u"); axs[0].set_ylabel("current i (×10⁻³)")
axs[0].plot([0], [0], "o", ms=5, color=INK)
axs[1].plot(q * 1000, phi, color=S2)
axs[1].set_title("b  Flux against charge: one curve"); axs[1].set_xlabel("charge q (×10⁻³)"); axs[1].set_ylabel("flux φ")
save(fig, "l3-2-memristor", "Ideal memristor driven by sin(pi t): current against voltage traces a pinched loop; flux against charge is a single curve")

# ---------- L3.3: window function and hard switching ----------
fig, axs = plt.subplots(1, 2, figsize=(7.8, 3.4), gridspec_kw=dict(wspace=0.38))
xx = np.linspace(0, 1, 400)
for nwin, c in [(1, S1), (10, S2)]:
    axs[0].plot(xx, 1 - (2 * xx - 1)**(2 * nwin), color=c)
axs[0].annotate("n = 1", (0.5, 1), xytext=(0.22, 0.62), fontsize=10.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].annotate("n = 10", (0.93, 0.88), xytext=(0.62, 0.45), fontsize=10.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].set_title("a  Window: the speed factor on dx/dt"); axs[0].set_xlabel("state x"); axs[0].set_ylabel("1 − (2x − 1)²ⁿ")
def run(win, amp=1.2, T=4.0):
    def rhs(tt, y):
        x = y[0]; M = x + (1 - x) * r; i_ = amp * np.sin(np.pi * tt) / M
        w = 1.0 if win is None else 1 - (2 * x - 1)**(2 * win)
        return [w * i_ / beta]
    ev = lambda tt, y: y[0] + (1 - y[0]) * r - 0.05; ev.terminal = True
    return solve_ivp(rhs, (0, T), [x0], max_step=0.001, events=ev)
for win, c, lab, xy in [(None, S3, "no window: M falls through 1\ntoward 0, current blows up", (0.44, 0.13)), (10, S2, "window n = 10:\nM levels off at 1", (0.82, 4.0))]:
    sol = run(win, T=1.0); Mx = sol.y[0] + (1 - sol.y[0]) * r
    axs[1].plot(sol.t, Mx, color=c)
    print("window", win, "end t", sol.t[-1], "min M", Mx.min())
    k = len(sol.t) - 1 if win is None else np.argmin(np.abs(sol.t - 0.95))
    axs[1].annotate(lab, (sol.t[k], Mx[k]), xytext=xy, fontsize=9.5, ha="center",
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[1].axhline(1, color=MUTED, lw=0.8, ls=(0, (4, 3))); axs[1].text(0.02, 1.15, "M = 1, the smallest real value", fontsize=9, va="bottom")
axs[1].set_yscale("log"); axs[1].set_ylim(0.03, 300); axs[1].set_xlim(0, 1)
axs[1].set_title("b  Input 1.2·sin πt, over the bound"); axs[1].set_xlabel("time t"); axs[1].set_ylabel("resistance M (log scale)")
save(fig, "l3-3-window", "Window functions for n = 1 and n = 10; state trajectories for an over-large input with and without the window")

# ---------- L3.4 and L3.5: multiplicative coupling, time change, IAF ----------
I0, b, c_amp, Tu = 10.0, 1.0, 0.6, 50.0
f = lambda tt, y: np.array(hh(tt, y, lambda _: I0))
warm = solve_ivp(f, (0, 200), y_rest, max_step=0.02)
ystart = warm.y[:, -1]
Tend = 120.0
uu = lambda tt: c_amp * np.sin(2 * np.pi * tt / Tu)
sig = lambda tt: b * tt + c_amp * Tu / (2 * np.pi) * (1 - np.cos(2 * np.pi * tt / Tu))
X = solve_ivp(f, (0, sig(Tend) + 5), ystart, max_step=0.01, dense_output=True, rtol=1e-9, atol=1e-9)
Y = solve_ivp(lambda tt, y: (b + uu(tt)) * f(tt, y), (0, Tend), ystart, max_step=0.01, dense_output=True, rtol=1e-9, atol=1e-9)
tt = np.arange(0, Tend, 0.002)
y1 = Y.sol(tt)[0]; x1 = X.sol(tt)[0]; x1w = X.sol(sig(tt))[0]
print("time-change max |y1 - x1(sigma)| mV:", np.abs(y1 - x1w).max())
def peaks(t_, v_):
    k = (v_[1:-1] > v_[:-2]) & (v_[1:-1] >= v_[2:]) & (v_[1:-1] > 50)
    return t_[1:-1][k]
tk = peaks(tt, y1)
ss = np.arange(0, sig(Tend) + 3, 0.002); delta = peaks(ss, X.sol(ss)[0])
print("delta", delta[:4], "intervals", np.diff(delta)[:3], "tk", tk)

fig, axs = plt.subplots(3, 1, figsize=(7.2, 6.6), sharex=False, gridspec_kw=dict(height_ratios=[0.6, 1, 1], hspace=0.55))
axs[0].plot(tt, b + uu(tt), color=INK, lw=1.6); axs[0].axhline(1, color=MUTED, lw=0.8, ls=(0, (4, 3)))
axs[0].set_title("a  The input sets the clock speed b + u(t)"); axs[0].set_ylabel("b + u"); axs[0].set_xlim(0, Tend)
axs[0].text(Tend * 0.99, 1.62, "faster", ha="right", fontsize=9.5); axs[0].text(Tend * 0.99, 0.42, "slower", ha="right", fontsize=9.5)
axs[0].set_ylim(0.25, 1.85)
axs[1].plot(tt, x1, color=S2, lw=1.2); axs[1].plot(tt, y1, color=S1, lw=1.8)
ky = np.argmin(np.abs(tt - 112.82)); axs[1].annotate("with input", (112.82, y1[ky]), xytext=(98, 112), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[1].set_title("b  Same neuron on the real clock, without input and with it"); axs[1].set_ylim(-20, 125)
kx = np.argmin(np.abs(tt - 89.5)); axs[1].annotate("without input", (89.5, x1[kx]), xytext=(70, 112), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8)); axs[1].set_ylabel("V (mV)"); axs[1].set_xlim(0, Tend)
axs[1].set_xlabel("time t (ms)")
axs[2].plot(ss[ss <= sig(Tend)], X.sol(ss[ss <= sig(Tend)])[0], color=S2, lw=3.2)
axs[2].plot(sig(tt), y1, color=S1, lw=1.3)
axs[2].set_title("c  The driven trace replotted against its own clock σ(t): it lands on the undriven one")
axs[2].set_ylabel("V (mV)"); axs[2].set_xlabel("warped time σ(t) = bt + ∫u (ms)"); axs[2].set_xlim(0, sig(Tend))
save(fig, "l3-4-timechange", "Input gain over time; Hodgkin-Huxley voltage with and without multiplicative input; the driven voltage plotted against the warped clock coincides with the undriven voltage")

# IAF with thresholds delta_{k+1}-delta_k, delta_0 = t_0 = 0
thr = np.diff(np.concatenate([[0.0], delta]))
from scipy.optimize import brentq
tiaf = []; last = 0.0
for k_ in range(len(thr)):
    g = lambda t_: sig(t_) - sig(last) - thr[k_]
    if g(Tend) < 0: break
    last = brentq(g, last, Tend, xtol=1e-12); tiaf.append(last)
integ = np.zeros_like(tt); prev = np.concatenate([[0.0], tiaf])
for j, t_ in enumerate(tt):
    kk = np.searchsorted(tiaf, t_, side="right"); integ[j] = sig(t_) - sig(prev[kk])
tiaf = np.array(tiaf)
nmatch = min(len(tiaf), len(tk))
print("IAF vs HH spike times max diff ms:", np.abs(tiaf[:nmatch] - tk[:nmatch]).max(), len(tiaf), len(tk))
fig, axs = plt.subplots(2, 1, figsize=(7.2, 4.9), sharex=True, gridspec_kw=dict(hspace=0.45))
axs[0].plot(tt, y1, color=S1, lw=1.6)
axs[0].plot(tk, Y.sol(tk)[0], "o", ms=5, color=S1)
axs[0].set_title("a  Hodgkin-Huxley with multiplicative input: spikes at the peaks"); axs[0].set_ylabel("V (mV)")
axs[1].plot(tt, integ, color=S2, lw=1.6)
for k_, t_ in enumerate(tiaf):
    lo = 0 if k_ == 0 else tiaf[k_ - 1]
    axs[1].plot([lo, t_], [thr[k_], thr[k_]], color=MUTED, lw=0.9, ls=(0, (4, 3)))
for t_ in tk:
    for a_ in axs: a_.axvline(t_, color=RULE, lw=1.0, zorder=0)
axs[1].set_title("b  Integrate-and-fire: integrate b + u, fire and reset at the threshold (dashed)")
axs[1].set_ylabel("∫ (b + u) ds (ms)"); axs[1].set_xlabel("time t (ms)"); axs[1].set_xlim(0, Tend)
save(fig, "l3-5-iaf", "Hodgkin-Huxley spikes with multiplicative input and the integrate-and-fire integrator reaching its thresholds at the same times")
