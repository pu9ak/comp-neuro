"""Figures for guide 2, Lecture 7 (the geometry of decoding)."""
import sys; sys.path.insert(0, "/home/claude/tools")
from figlib import *
from tem import *
from scipy.interpolate import interp1d

Om = 2 * np.pi * 30; Tn = np.pi / Om
u = bandlimited(None, Om, 0.05, 0.35, amp=0.4, seed=3)
t = np.linspace(0, 0.4, 4001); m = (t > 0.08) & (t < 0.32); ms = t * 1000
b, kd = 1.0, 0.008
tk = iaf_encode(u, b, kd, 0, 0.4); G, sk = G_iaf(tk, Om); q = kd - b * np.diff(tk)
def shade(ax): ax.axvspan(0, 80, color=RULE, alpha=0.5, lw=0); ax.axvspan(320, 400, color=RULE, alpha=0.5, lw=0)

# ---------- L7.1: evaluation is an inner product with a sinc ----------
s0 = 0.2052
tw = np.linspace(-1.5, 2.0, 350001); val = np.trapezoid(u(tw) * sinc_g(s0 - tw, Om), tw)
print("L7.1 inner product", val, "u(s)", u(s0))
tt = np.linspace(0.08, 0.33, 1001); gk = sinc_g(s0 - tt, Om); prod = u(tt) * gk
fig, axs = plt.subplots(2, 1, figsize=(7.2, 4.6), sharex=True, gridspec_kw=dict(hspace=0.45))
axs[0].plot(tt * 1000, u(tt), color=S1); axs[0].plot(tt * 1000, gk / gk.max() * 0.4, color=S2, lw=1.3)
axs[0].plot([s0 * 1000], [u(s0)], "o", ms=6, color=INK)
axs[0].annotate(f"u(s) = {u(s0):.3f}", (s0 * 1000, u(s0)), xytext=(10, 6), textcoords="offset points", fontsize=10)
axs[0].annotate("sinc centred at s (scaled)", (226, gk[np.argmin(abs(tt - 0.226))] / gk.max() * 0.4), xytext=(245, 0.3), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].set_title("a  A bandlimited u, and the sinc g(s − t) centred at s = 205 ms")
axs[1].fill_between(tt * 1000, prod, 0, color=S2, alpha=0.35, lw=0); axs[1].plot(tt * 1000, prod, color=S2, lw=1.2)
axs[1].set_title(f"b  Their product u(t)·g(s − t): its total signed area is {val:.3f} = u(s)")
axs[1].set_xlabel("t (ms)"); axs[1].set_xlim(80, 330)
save(fig, "l7-1-kernel", "A bandlimited signal with a sinc centred at s; the area under their product equals the signal's value at s")

# ---------- L7.2: sampling functions ----------
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.4), gridspec_kw=dict(wspace=0.3), sharey=True)
l0 = 24; a_, b_ = tk[l0], tk[l0 + 1]; x = np.linspace(a_ - 0.05, b_ + 0.05, 801)
box = ((x >= a_) & (x <= b_)).astype(float)
chi = (Si(Om * (x - a_)) - Si(Om * (x - b_))) / np.pi
RC = 0.004; wexp = np.where(box > 0, np.exp(-(b_ - x) / RC), 0.0)
xs, wq = np.polynomial.legendre.leggauss(200); ss = 0.5 * (b_ - a_) * xs + 0.5 * (b_ + a_); ww = 0.5 * (b_ - a_) * wq * np.exp(-(b_ - ss) / RC)
chiL = (ww[None, :] * sinc_g(x[:, None] - ss[None, :], Om)).sum(1)
for ax, w_, c_, ttl in [(axs[0], box, chi, "a  Ideal IAF: the interval's box, low-passed"), (axs[1], wexp, chiL, "b  Leaky IAF: an exponentially weighted box, low-passed")]:
    scale = 1.0 / np.abs(c_).max() * 0.9
    ax.fill_between((x - a_) * 1000, w_, 0, color=S2, alpha=0.3, lw=0); ax.plot((x - a_) * 1000, w_, color=S2, lw=1.2)
    ax.plot((x - a_) * 1000, c_ * scale, color=S1, lw=2)
    ax.set_title(ttl); ax.set_xlabel("time from t_k (ms)")
axs[0].annotate("window on [t_k, t_k+1]", (4, 1.0), xytext=(14, 1.1), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].annotate("χ_k: the window passed\nthrough the low-pass filter", (-8, chi[np.argmin(abs(x - a_ + 0.008))] * 0.9 / np.abs(chi).max()), xytext=(-48, 0.6), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].set_ylim(-0.3, 1.3)
save(fig, "l7-2-chi", "Sampling functions: the interval's indicator and its low-passed version for the ideal IAF; the exponentially weighted indicator and its low-passed version for the leaky IAF")

# ---------- L7.3: what G looks like ----------
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.4), gridspec_kw=dict(wspace=0.32))
x = np.linspace(tk[l0] - 0.06, tk[l0 + 1] + 0.06, 801)
chi_l = (Si(Om * (x - tk[l0])) - Si(Om * (x - tk[l0 + 1]))) / np.pi
axs[0].plot((x - sk[l0]) * 1000, chi_l / chi_l.max(), color=S1, lw=2.4)
for kk, c_ in [(l0 - 2, S3), (l0, S2), (l0 + 3, S3)]:
    e = sinc_g(x - sk[kk], Om); axs[0].plot((x - sk[l0]) * 1000, e / e.max(), color=c_, lw=1.1)
axs[0].annotate("χ_l: measure with", (6, 0.85), xytext=(30, 0.88), fontsize=9, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].annotate("η_k = g(· − s_k):\nbuild with", ((sk[l0 + 3] - sk[l0]) * 1000 + 3, 0.8), xytext=(36, 0.45), fontsize=9, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].set_title("a  Measure with χ_l, build with η_k"); axs[0].set_xlabel("time from s_l (ms)")
off = np.arange(-12, 13)
for l in range(12, len(sk) - 12):
    axs[1].plot(off, [G[l, l + o] / G[l, l] for o in off], color=S1, lw=0.8, alpha=0.6)
axs[1].axhline(0, color=MUTED, lw=0.8)
axs[1].set_title("b  Rows of G = ⟨χ_l, η_k⟩, scaled"); axs[1].set_xlabel("k − l (coefficient index minus row index)")
axs[1].set_ylabel("[G]_lk / [G]_ll")
save(fig, "l7-3-G", "A sampling function and three sinc representation functions; rows of the matrix G concentrated near the diagonal")

# ---------- L7.4: singular values, tolerance, noise ----------
rng = np.random.default_rng(0)
tkn = tk + rng.normal(0, 2e-5, len(tk)); Gn, skn = G_iaf(tkn, Om); qn = kd - b * np.diff(tkn)
sv = np.linalg.svd(Gn, compute_uv=False)
errs = {}
for rc in [0.0, 1e-2]:
    uhn, _ = decode(Gn, qn, skn, Om, t, rcond=rc); errs[rc] = (rel_err(u(t), uhn, m), uhn)
print("L7.4 sv range", sv.max(), sv.min(), "errs", {k: v[0] for k, v in errs.items()})
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.4), gridspec_kw=dict(wspace=0.32, width_ratios=[0.8, 1.2]))
axs[0].semilogy(np.arange(1, len(sv) + 1), sv / sv.max(), "o", ms=4, color=S1)
axs[0].axhline(1e-2, color=MUTED, lw=0.8, ls=(0, (4, 3))); axs[0].text(len(sv), 1.3e-2, "tolerance 10⁻²", ha="right", fontsize=9)
axs[0].set_title("a  Singular values of G, largest = 1"); axs[0].set_xlabel("index i"); axs[0].set_ylabel("σ_i / σ_1")
axs[1].plot(ms, u(t), color=S1, lw=3.0, label="stimulus")
axs[1].plot(ms, errs[0.0][1], color=S3, lw=1.0, label=f"divide by every σ_i: error {errs[0.0][0]:.0%}")
axs[1].plot(ms, errs[1e-2][1], color=S2, lw=1.4, label=f"drop σ_i below tolerance: error {errs[1e-2][0]:.0%}")
shade(axs[1]); axs[1].legend(frameon=False, fontsize=9, loc="lower right"); axs[1].set_ylim(-0.75, 0.5); axs[1].set_xlim(0, 400)
axs[1].set_title("b  Spike times jittered by 20 µs"); axs[1].set_xlabel("time (ms)")
save(fig, "l7-4-svd", "Singular values of the decoding matrix on a log scale; reconstruction from jittered spike times with and without a tolerance on small singular values")

# ---------- L7.5: dendritic filter ----------
dt = 2e-5; tau_h = 0.004
th = np.arange(0, 0.06, dt); h = th / tau_h**2 * np.exp(-th / tau_h)
tg = np.arange(-0.4, 0.8, dt); ug = u(tg)
v_g = np.convolve(ug, h)[:len(tg)] * dt
vf = interp1d(tg, v_g)
lag = np.arange(-0.3, 0.3 + dt / 2, dt); gl = sinc_g(lag, Om)
psi_k = np.convolve(gl, h[::-1], mode="full")[len(h) - 1:len(h) - 1 + len(lag)] * dt   # (h~ * g)(lag)
K = np.convolve(psi_k, h, mode="full")[:len(lag)] * dt                                     # (h * h~ * g)(lag)
Kc = interp1d(lag, np.concatenate([[0], np.cumsum(0.5 * (K[1:] + K[:-1]) * dt)]), bounds_error=False, fill_value=(0, np.trapezoid(K, lag)))
psi_f = interp1d(lag, psi_k, bounds_error=False, fill_value=0.0)
tkd = iaf_encode(lambda x: vf(x), b, kd, 0, 0.4); skd = 0.5 * (tkd[:-1] + tkd[1:])
Gd = Kc(tkd[1:, None] - skd[None, :]) - Kc(tkd[:-1, None] - skd[None, :]); qd = kd - b * np.diff(tkd)
cd = np.linalg.pinv(Gd, rcond=1e-8) @ qd; uhd = (cd[None, :] * psi_f(t[:, None] - skd[None, :])).sum(1)
Gn0, sk0 = G_iaf(tkd, Om); uh0, _ = decode(Gn0, qd, sk0, Om, t)
ed, e0 = rel_err(u(t), uhd, m), rel_err(u(t), uh0, m)
print("L7.5 spikes", len(tkd), "err with filter", ed, "ignoring filter", e0, "vs v", rel_err(vf(t), uh0, m))
fig, axs = plt.subplots(2, 1, figsize=(7.2, 4.8), sharex=True, gridspec_kw=dict(hspace=0.45))
axs[0].plot(ms, u(t), color=S1, lw=2, label="stimulus u"); axs[0].plot(ms, vf(t), color=S3, lw=1.6, label="what reaches the soma, v = h * u")
axs[0].legend(frameon=False, fontsize=9, loc="lower right"); axs[0].set_ylim(-0.5, 0.48)
axs[0].set_title("a  A dendrite (alpha filter, 4 ms) smooths and delays the stimulus")
axs[1].plot(ms, u(t), color=S1, lw=3.0, label="stimulus u")
axs[1].plot(ms, uhd, color=S2, lw=1.4, label=f"decoder that knows h: error {ed:.0e}".replace("e-0", "×10⁻"))
axs[1].plot(ms, uh0, color=S3, lw=1.0, ls=(0, (4, 2)), label=f"decoder that ignores h: error {e0:.0%}")
shade(axs[1]); axs[1].legend(frameon=False, fontsize=9, loc="lower right"); axs[1].set_ylim(-0.6, 0.48); axs[1].set_xlim(0, 400)
axs[1].set_title(f"b  Recovering u itself from the {len(tkd)} spikes"); axs[1].set_xlabel("time (ms)")
save(fig, "l7-5-dendrite", "Stimulus and its dendritically filtered version; reconstruction of the stimulus by a decoder that knows the filter and one that ignores it")

# ---------- L7.6 and L7.7: thresholding with feedback, ON-OFF pair ----------
A, tau, d = 0.5, 0.002, 0.0
def taf(sign, dtt=1e-5):
    tgg = np.arange(0, 0.4, dtt); uu = u(tgg); sp = []
    for j, t_ in enumerate(tgg):
        fb = sum(A * np.exp(-(t_ - tl) / tau) for tl in sp[-20:])
        if (sign > 0 and uu[j] - fb >= d) or (sign < 0 and uu[j] + fb <= -d): sp.append(t_)
    return np.array(sp)
on, off = taf(1), taf(-1)
qon = np.array([d + sum(A * np.exp(-(on[k] - on[l]) / tau) for l in range(k)) for k in range(len(on))])
qoff = np.array([-d - sum(A * np.exp(-(off[k] - off[l]) / tau) for l in range(k)) for k in range(len(off))])
def dec_pts(tks, qq):
    Gp = sinc_g(tks[:, None] - tks[None, :], Om); c_ = np.linalg.pinv(Gp, rcond=1e-8) @ qq
    return (c_[None, :] * sinc_g(t[:, None] - tks[None, :], Om)).sum(1)
uon = dec_pts(on, qon); upair = dec_pts(np.concatenate([on, off]), np.concatenate([qon, qoff]))
eon, epair = rel_err(u(t), uon, m), rel_err(u(t), upair, m)
inw = lambda x: x[(x > 0.08) & (x < 0.32)]
print("L7.6 ON", len(on), "rate in window", len(inw(on)) / 0.24, "gap", np.diff(inw(on)).max() * 1000, "err", eon, "| pair", len(on) + len(off), "err", epair)
fig, axs = plt.subplots(2, 1, figsize=(7.2, 4.8), sharex=True, gridspec_kw=dict(hspace=0.45))
axs[0].plot(ms, u(t), color=S1, lw=2); axs[0].plot(on * 1000, u(on), "o", ms=3.5, color=INK)
gi = np.argmax(np.diff(inw(on))); g0, g1 = inw(on)[gi], inw(on)[gi + 1]
axs[0].axvspan(g0 * 1000, g1 * 1000, color=RULE, alpha=0.7, lw=0); axs[0].text((g0 + g1) / 2 * 1000, 0.38, f"silent {1000*(g1-g0):.0f} ms", ha="center", fontsize=9.5)
axs[0].set_title(f"a  One neuron with feedback: {len(inw(on))/0.24:.0f} spikes/s on average (Nyquist: 60/s), all while u > 0")
axs[0].set_ylim(-0.5, 0.5)
axs[1].plot(ms, u(t), color=S1, lw=3.0, label="stimulus"); axs[1].plot(ms, uon, color=S2, lw=1.3, label=f"decoded from this neuron: error {eon:.0%}")
shade(axs[1]); axs[1].legend(frameon=False, fontsize=9, loc="lower right"); axs[1].set_ylim(-1.0, 0.6); axs[1].set_xlim(0, 400)
axs[1].set_title("b  Decoding fails where there are no spikes"); axs[1].set_xlabel("time (ms)")
save(fig, "l7-6-taf", "Thresholding neuron with feedback firing only while the stimulus is positive, leaving long silent gaps; reconstruction fails in the gaps")
fig, axs = plt.subplots(2, 1, figsize=(7.2, 4.8), sharex=True, gridspec_kw=dict(hspace=0.45))
axs[0].plot(ms, u(t), color=INK, lw=1.2)
axs[0].plot(on * 1000, u(on), "o", ms=3.5, color=S1, label=f"ON neuron ({len(on)} spikes)"); axs[0].plot(off * 1000, u(off), "o", ms=3.5, color=S2, label=f"OFF neuron ({len(off)} spikes)")
axs[0].legend(frameon=False, fontsize=9, loc="lower right"); axs[0].set_ylim(-0.5, 0.48)
axs[0].set_title("a  An ON-OFF pair: one fires while u is up, the other while u is down")
axs[1].plot(ms, u(t), color=S1, lw=3.0, label="stimulus"); axs[1].plot(ms, upair, color=S2, lw=1.3, label=f"decoded from both trains together: error {epair:.1%}")
shade(axs[1]); axs[1].legend(frameon=False, fontsize=9, loc="lower right"); axs[1].set_ylim(-0.5, 0.48); axs[1].set_xlim(0, 400)
axs[1].set_title("b  Joint decoding"); axs[1].set_xlabel("time (ms)")
save(fig, "l7-7-onoff", "ON and OFF neurons firing on opposite halves of the stimulus; joint decoding recovers it")
