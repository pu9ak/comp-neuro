"""Figures for guide 4, Lecture 10 (channel identification). Band 25 Hz (Nyquist rate 50/s)."""
import sys; sys.path.insert(0, "/home/claude/tools")
from figlib import *
from tem import *
from scipy.interpolate import interp1d
from scipy.signal import fftconvolve

Om = 2 * np.pi * 25; dt = 1e-4
TT = 1.4; tg = np.arange(-1.6, TT + 1.6, dt)
th = np.arange(0, 0.1, dt)
h = th * np.exp(-th / 0.015) * (np.cos(2 * np.pi * 8 * th) + np.cos(2 * np.pi * 30 * th)); h /= np.abs(h).max()
lag = np.arange(-1.5, 1.5, dt); gl = sinc_g(lag, Om)
Ph_full = fftconvolve(gl, h)[:len(lag)] * dt   # (h*g)(lag) with h starting at 0
Ph = interp1d(lag, Ph_full, bounds_error=False, fill_value=0.0)
tt = np.linspace(-0.05, 0.15, 801); hin = interp1d(th, h, bounds_error=False, fill_value=0.0)
mwin = (tt >= 0) & (tt <= 0.1)

def stim(seed, amp=0.35):
    return bandlimited(None, Om, 0.0, TT, amp=amp, seed=seed)
def encode(u, rate, b=1.0):
    ug = u(tg); v = fftconvolve(ug, h)[:len(tg)] * dt; vf = interp1d(tg, v)
    Cd = b / rate
    return iaf_encode(lambda x: vf(x), b, Cd, 0, TT, dt=2e-5), Cd, vf
def U_int(u):
    ug = u(tg); return interp1d(tg, np.concatenate([[0], np.cumsum(0.5 * (ug[1:] + ug[:-1]) * dt)]), bounds_error=False, fill_value="extrapolate")
def identify(trials, W=(0.4, 1.0), b=1.0):
    tau = 0.5 * (W[0] + W[1]); Tc = 0.05; rows = []; qs = []; cens = []
    sel = [(Uf, tk[(tk >= W[0]) & (tk <= W[1])], Cd) for (Uf, tk, Cd) in trials]
    for (_, tkj, _) in sel: cens.append(tkj - tau + Tc)
    cen = np.concatenate(cens)
    for (Uf, tki, Cd) in sel:
        rows.append(Uf(tki[1:, None] - cen[None, :]) - Uf(tki[:-1, None] - cen[None, :])); qs.append(Cd - b * np.diff(tki))
    G = np.vstack(rows); q = np.concatenate(qs)
    c = np.linalg.pinv(G, rcond=1e-8) @ q
    est = (c[None, :] * sinc_g(tt[:, None] - cen[None, :], Om)).sum(1)
    return est, sum(len(x) - 1 for x in [s[1] for s in sel])
def err(est): return np.sqrt(np.mean((est - Ph(tt))[mwin]**2) / np.mean(Ph(tt)[mwin]**2))

u0 = stim(31); U0 = U_int(u0)
tk100, Cd100, vf0 = encode(u0, 100); est100, n100 = identify([(U0, tk100, Cd100)])
tk25, Cd25, _ = encode(u0, 25); est25, n25 = identify([(U0, tk25, Cd25)])
e100, e25 = err(est100), err(est25)
print("one trial: rate100 meas", n100, "err", e100, "| rate25 meas", n25, "err", e25, "| h vs Ph", np.sqrt(np.mean((hin(tt) - Ph(tt))[mwin]**2) / np.mean(Ph(tt)[mwin]**2)))

# ---------- L10.2: an I/O pair ----------
tp = np.linspace(0.3, 0.9, 1201)
fig, axs = plt.subplots(3, 1, figsize=(7.2, 4.8), sharex=True, gridspec_kw=dict(hspace=0.5, height_ratios=[1, 1, 0.45]))
axs[0].plot(tp * 1000, u0(tp), color=S1); axs[0].set_title("a  Stimulus u: chosen by the experimenter, known"); axs[0].set_ylabel("u")
axs[1].plot(tp * 1000, vf0(tp), color=INK, lw=1.0, ls=(0, (4, 2))); axs[1].set_title("b  Dendritic current u * h: never observed, because h is unknown"); axs[1].set_ylabel("u * h")
sel = tk100[(tk100 >= 0.3) & (tk100 <= 0.9)]
axs[2].plot(sel * 1000, np.zeros_like(sel), "|", ms=14, mew=1.5, color=S2); axs[2].set_yticks([])
axs[2].set_title("c  Spike times: recorded, known"); axs[2].set_xlabel("time (ms)"); axs[2].set_xlim(300, 900)
save(fig, "l10-2-iopair", "An input-output pair: the known stimulus, the unobserved filtered current, and the recorded spike times")

# ---------- L10.3: what can be identified ----------
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.4), gridspec_kw=dict(wspace=0.3))
axs[0].plot(tt * 1000, hin(tt), color=S1, lw=1.2, label="true filter h (has 30 Hz content)")
axs[0].plot(tt * 1000, Ph(tt), color=S2, lw=2.2, label="its in-band part Ph (0–25 Hz)")
axs[0].legend(frameon=False, fontsize=9, loc="lower right"); axs[0].set_title("a  h and its projection Ph = h * g"); axs[0].set_xlabel("time (ms)")
axs[0].set_ylim(-1.35, 1.25)
tq = np.linspace(0.3, 0.9, 1201); ug = u0(tg)
vPh = fftconvolve(ug, Ph(lag))[:len(tg)] * dt
vPh_f = interp1d(tg + lag[0], vPh, bounds_error=False, fill_value=0.0)
axs[1].plot(tq * 1000, vf0(tq), color=S1, lw=3.0, label="u * h"); axs[1].plot(tq * 1000, vPh_f(tq), color=S2, lw=1.3, label="u * Ph")
axs[1].legend(frameon=False, fontsize=9, loc="upper left"); axs[1].set_title("b  A bandlimited u cannot tell them apart"); axs[1].set_xlabel("time (ms)")
print("max |u*h - u*Ph|", np.abs(vf0(tq) - vPh_f(tq)).max(), "max |u*h|", np.abs(vf0(tq)).max())
save(fig, "l10-3-projection", "A filter with out-of-band content and its in-band projection differ, yet produce the same output for a bandlimited stimulus")

# ---------- L10.5: one recording, above and below Nyquist ----------
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.4), gridspec_kw=dict(wspace=0.15), sharey=True)
for ax, est, e, n, r in [(axs[0], est100, e100, n100, 100), (axs[1], est25, e25, n25, 25)]:
    ax.plot(tt * 1000, Ph(tt), color=S1, lw=3.0, label="Ph (target)"); ax.plot(tt * 1000, est, color=S2, lw=1.3, label="identified")
    ax.axvspan(-50, 0, color=RULE, alpha=0.5, lw=0); ax.axvspan(100, 150, color=RULE, alpha=0.5, lw=0)
    ax.set_title(f"{'a' if r == 100 else 'b'}  {r} spikes/s: error " + (sci(e) if e < 0.01 else f"{e:.0%}"))
    ax.set_xlabel("time (ms)"); ax.set_xlim(-50, 150)
axs[0].legend(frameon=False, fontsize=9, loc="lower right"); axs[0].set_ylim(-0.55, 0.45)
save(fig, "l10-5-identify", "Filter identified from one 0.6 s recording: matches the in-band filter at 100 spikes per second, fails at 25")

# ---------- L10.6: CIM with several stimuli ----------
trials = []
for sd in [31, 32, 33, 34, 35]:
    uu = stim(sd); tkk, Cd, _ = encode(uu, 25); trials.append((U_int(uu), tkk, Cd))
errsN = []; ests = {}
for Nt in range(1, 6):
    e_, n_ = identify(trials[:Nt]); errsN.append(err(e_)); ests[Nt] = e_
print("CIM errors by N", np.round(errsN, 5))
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.4), gridspec_kw=dict(wspace=0.32, width_ratios=[0.8, 1.2]))
axs[0].semilogy(range(1, 6), errsN, "o-", color=S1, ms=5); axs[0].axvline(2, color=MUTED, lw=0.8, ls=(0, (4, 3)))
axs[0].text(2.1, max(errsN) * 0.7, "N·25/s passes\nNyquist (50/s)", fontsize=9)
axs[0].set_xlabel("number of stimuli N"); axs[0].set_ylabel("error against Ph"); axs[0].set_xticks(range(1, 6)); axs[0].set_title("a  Error against the number of trials")
axs[1].plot(tt * 1000, Ph(tt), color=S1, lw=3.0, label="Ph (target)"); axs[1].plot(tt * 1000, ests[5], color=S2, lw=1.3, label=f"5 trials at 25 spikes/s: error {sci(errsN[-1])}")
axs[1].axvspan(-50, 0, color=RULE, alpha=0.5, lw=0); axs[1].axvspan(100, 150, color=RULE, alpha=0.5, lw=0)
axs[1].legend(frameon=False, fontsize=9, loc="lower right"); axs[1].set_ylim(-0.55, 0.45); axs[1].set_xlim(-50, 150)
axs[1].set_title("b  The slow neuron, five stimuli"); axs[1].set_xlabel("time (ms)")
save(fig, "l10-6-cim", "Identification error falling with the number of stimuli for a neuron firing at half the Nyquist rate; the filter identified from five trials")
