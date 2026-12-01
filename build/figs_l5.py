"""Figures for guide 1, Lecture 5. Hodgkin-Huxley with book ch. 2 constants (rest = 0 mV); synapse formulas use
absolute voltage, V_abs = V - 65 mV. Receptor rates from the slides (book section 5.3)."""
import sys; sys.path.insert(0, "/home/claude/tools")
from figlib import *
from scipy.integrate import solve_ivp

# ---------- presynaptic spike and transmitter ----------
def pre(pulses, T):
    f = lambda t, y: hh(t, y, lambda tt: 40.0 if any(p <= tt < p + 0.5 for p in pulses) else 0.0)
    return solve_ivp(f, (0, T), y_rest, max_step=0.01, dense_output=True)
NTf = lambda Vabs: 1.0 / (1 + np.exp(-(Vabs - 2.0) / 5.0))
sp = pre([1.0], 40)
def NT1(t):
    t = np.asarray(t, float); out = np.zeros_like(t); m = (t >= 0) & (t < 40)
    out[m] = NTf(sp.sol(t[m])[0] - 65); return out

def gate(alpha, beta, NT, T, dt=0.005):
    t = np.arange(0, T, dt); nt = NT(t); s = np.zeros_like(t)
    for j in range(1, len(t)):
        s[j] = s[j-1] + dt * (alpha * nt[j-1] * (1 - s[j-1]) - beta * s[j-1])
    return t, s

# ---------- L5.4: spike -> transmitter -> AMPA gate ----------
t, sA = gate(1.1, 0.19, NT1, 30)
fig, axs = plt.subplots(3, 1, figsize=(7.0, 5.6), sharex=True, gridspec_kw=dict(hspace=0.5))
axs[0].plot(t, sp.sol(t)[0] - 65, color=S1); axs[0].set_ylabel("V_pre (mV)")
axs[0].set_title("a  Presynaptic spike (absolute voltage)")
axs[1].plot(t, NT1(t), color=S2); axs[1].set_ylabel("[NT] (mM)")
axs[1].set_title("b  Transmitter in the cleft: a sigmoid of V_pre turns the spike into a ~1 ms pulse")
axs[2].plot(t, sA, color=S3); axs[2].set_ylabel("s (open fraction)")
k = sA.argmax(); axs[2].annotate(f"peak {sA[k]:.2f}", (t[k], sA[k]), xytext=(8, -2), textcoords="offset points", fontsize=10)
axs[2].annotate("decays at rate β = 0.19 /ms\n(time constant 5.3 ms)", (14, sA[np.argmin(abs(t - 14))]), xytext=(17, 0.45), fontsize=10,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[2].set_title("c  AMPA receptor gate: rises while transmitter is present, then decays")
axs[2].set_xlabel("time (ms)"); axs[2].set_xlim(0, 30)
save(fig, "l5-4-kinetics", "Presynaptic spike, transmitter concentration pulse, and AMPA gate rising and decaying")
print("AMPA peak", sA.max(), "NT half-width", (NT1(t) > 0.5).sum() * 0.005)

# ---------- L5.5: receptor types; NMDA magnesium block ----------
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.6), gridspec_kw=dict(wspace=0.36))
peaks = {}
for (a_, b_, nm, c) in [(1.1, 0.19, "AMPA", S1), (5.0, 0.18, "GABA-A", S3), (0.072, 0.0066, "NMDA", S2)]:
    t, s = gate(a_, b_, NT1, 400, dt=0.01); peaks[nm] = s.max()
    m = t > 1.0
    axs[0].plot(t[m] - 1.0, s[m] / s.max(), color=c, lw=1.8)
    peaks[nm + "_curve"] = (t[m] - 1.0, s[m] / s.max())
for nm, xl, xt in [("GABA-A", 12, (2.2, 0.12)), ("AMPA", 14, (25, 0.42)), ("NMDA", 150, (120, 0.86))]:
    tc, sc = peaks[nm + "_curve"]; y_ = sc[np.argmin(abs(tc - xl))]
    axs[0].annotate(nm, (xl, y_), xytext=xt, fontsize=10, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].set_xscale("log"); axs[0].set_xlim(0.3, 600)
axs[0].set_title("a  One presynaptic spike, three receptors"); axs[0].set_xlabel("time after the spike (ms, log scale)"); axs[0].set_ylabel("gate / its peak")
Vabs = np.linspace(-100, 40, 400)
for mg, c in [(1.0, S1), (2.0, S2)]:
    G = 1 / (1 + mg / 3.57 * np.exp(-Vabs / 16.13)); axs[1].plot(Vabs, G, color=c)
    e12 = 16.13 * np.log(mg / 3.57)
    axs[1].plot([e12], [0.5], "o", ms=5, color=c)
    axs[1].annotate(f"[Mg²⁺] = {mg:g} mM", (e12, 0.5), xytext=(-8, 4) if mg == 1 else (8, -12), textcoords="offset points",
                    ha="right" if mg == 1 else "left", fontsize=10)
axs[1].axvline(-65, color=MUTED, lw=0.8, ls=(0, (4, 3))); axs[1].text(-63, 0.9, "rest", fontsize=9.5)
axs[1].set_title("b  NMDA: fraction not blocked by Mg²⁺"); axs[1].set_xlabel("postsynaptic V (mV, absolute)"); axs[1].set_ylabel("G_NMDA(V)")
save(fig, "l5-5-receptors", "Gate time courses after one spike for AMPA, GABA-A and NMDA, normalized; NMDA magnesium unblock curve against voltage for 1 and 2 mM")
print("peaks", {k:v for k,v in peaks.items() if not k.endswith("_curve")}, "G at rest 2mM", 1 / (1 + 2 / 3.57 * np.exp(65 / 16.13)))

# ---------- L5.2: excitation, shunting, hyperpolarizing inhibition ----------
def run(ES, g=1.0, on=(40, 100), I0=10.0):
    def f(t, y):
        d = hh(t, y, lambda _: I0); s = g if on[0] <= t < on[1] else 0.0
        d[0] -= s * (y[0] - ES) / Cm; return d
    return solve_ivp(f, (0, 140), y_rest, max_step=0.02, dense_output=True)
fig, axs = plt.subplots(3, 1, figsize=(7.2, 6.0), sharex=True, gridspec_kw=dict(hspace=0.5))
tt = np.arange(0, 140, 0.02)
for ax, (ES, c, ttl) in zip(axs, [(65, S1, "a  E_S = 65 mV, above threshold: excitatory, fires faster"),
                                   (8, S2, "b  E_S = 8 mV, above rest but below threshold: shunting, silences the cell"),
                                   (-15, S3, "c  E_S = −15 mV, below rest: hyperpolarizing inhibition")]):
    V = run(ES).sol(tt)[0]
    ax.axvspan(40, 100, color=RULE, alpha=0.6, lw=0)
    ax.plot(tt, V, color=c, lw=1.3); ax.axhline(ES if ES < 60 else 65, color=MUTED, lw=0.8, ls=(0, (4, 3)))
    ax.text(138, (ES if ES < 60 else 65) + 4, f"E_S", ha="right", fontsize=9.5)
    ax.set_title(ttl); ax.set_ylabel("V (mV)"); ax.set_ylim(-25, 120)
axs[0].text(70, 106, "synapse on", ha="center", fontsize=9.5)
axs[2].set_xlabel("time (ms)"); axs[2].set_xlim(0, 140)
save(fig, "l5-2-shunting", "Hodgkin-Huxley firing under constant drive; a synaptic conductance switched on from 40 to 100 ms with three reversal potentials: excitatory, shunting and hyperpolarizing")

# ---------- L5.3: difference of exponentials, alpha function, summation ----------
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.5), gridspec_kw=dict(wspace=0.3))
t = np.linspace(0, 30, 1500)
t1_, t2_ = 5.0, 1.0
d = np.exp(-t / t1_) - np.exp(-t / t2_); d /= d.max()
al = t / 2.0 * np.exp(1 - t / 2.0)
axs[0].plot(t, d, color=S1); axs[0].plot(t, al, color=S2)
axs[0].annotate("difference of exponentials\nτ₁ = 5, τ₂ = 1 ms", (9, d[np.argmin(abs(t - 9))]), xytext=(12, 0.72), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].annotate("alpha function, τ = 2 ms", (5, al[np.argmin(abs(t - 5))]), xytext=(9, 0.25), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].set_title("a  Conductance after one spike (peak = 1)"); axs[0].set_xlabel("time after the spike (ms)"); axs[0].set_ylabel("g / g_max")
spikes = [5, 12, 16, 19, 35]
t = np.linspace(0, 60, 3000)
tot = np.zeros_like(t)
for tk in spikes:
    a_ = np.where(t >= tk, (t - tk) / 2.0 * np.exp(1 - (t - tk) / 2.0), 0.0); tot += a_
    axs[1].plot(t, a_, color=S2, lw=0.9, alpha=0.9)
axs[1].plot(t, tot, color=S1, lw=2)
axs[1].plot(spikes, [-0.12] * len(spikes), "|", ms=10, mew=2, color=INK)
axs[1].text(42, -0.12, "spikes", va="center", fontsize=9.5)
axs[1].annotate("sum s(t)", (20.5, tot[np.argmin(abs(t - 20.5))]), xytext=(30, 1.6), fontsize=10, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[1].annotate("one alpha per spike", (38, 0.7), xytext=(42, 1.05), fontsize=10, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[1].set_title("b  A spike train: shifted copies add up"); axs[1].set_xlabel("time (ms)"); axs[1].set_ylim(-0.25, 2.1)
save(fig, "l5-3-alpha", "Difference of exponentials and alpha function after one spike; alpha responses to a spike train summing")

# ---------- L5.6: GABA-B, one spike vs a burst ----------
a1, b1, a2, b2, gam = 0.09, 0.0012, 0.18, 0.034, 100.0
def gabab(train, T=600, dt=0.01):
    t = np.arange(0, T, dt); nt = np.zeros_like(t)
    for tk in train: nt += NT1(t - tk + 1.0)
    x1 = np.zeros_like(t); x2 = np.zeros_like(t)
    for j in range(1, len(t)):
        x1[j] = x1[j-1] + dt * (a1 * nt[j-1] * (1 - x1[j-1]) - b1 * x1[j-1])
        x2[j] = x2[j-1] + dt * (a2 * x1[j-1] - b2 * x2[j-1])
    return t, x2, x2**4 / (x2**4 + gam)
t, x2s, acs = gabab([10.0]); t, x2b, acb = gabab([10.0 + 10 * k for k in range(20)])
print("GABA-B one spike x2 max", x2s.max(), "act", acs.max(), "| burst x2", x2b.max(), "act", acb.max(), "ratio vs 20x single", acb.max() / (20 * acs.max()))
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.5), gridspec_kw=dict(wspace=0.34))
axs[0].plot(t, x2b, color=S1); axs[0].plot(t, x2s, color=S2)
axs[0].axhline(100**0.25, color=MUTED, lw=0.8, ls=(0, (4, 3))); axs[0].text(590, 100**0.25 - 0.1, "half activation, x₂ = 3.16", ha="right", va="top", fontsize=9)
axs[0].annotate("20 spikes at 100 Hz", (200, x2b[np.argmin(abs(t - 200))]), xytext=(330, 1.9), fontsize=10, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].annotate("one spike", (60, x2s[np.argmin(abs(t - 60))]), xytext=(120, 1.0), fontsize=10, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].set_title("a  G-protein signal x₂"); axs[0].set_xlabel("time (ms)"); axs[0].set_ylabel("x₂"); axs[0].set_xlim(0, 600)
axs[1].plot(t, acb, color=S1); axs[1].plot(t, acs, color=S2)
axs[1].annotate(f"burst: peak {acb.max():.2f}", (t[acb.argmax()], acb.max()), xytext=(250, 0.38), fontsize=10, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[1].annotate(f"one spike: peak {acs.max():.4f}\n(flat at this scale)", (100, 0), xytext=(250, 0.12), fontsize=10, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[1].set_title("b  Channel activation x₂⁴ / (x₂⁴ + 100)"); axs[1].set_xlabel("time (ms)"); axs[1].set_ylabel("activation"); axs[1].set_xlim(0, 600)
save(fig, "l5-6-gabab", "GABA-B second-stage signal and channel activation after one spike and after a burst of 20 spikes")
