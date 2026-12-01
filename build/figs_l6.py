"""Figures for guide 2, Lecture 6 (time encoding and decoding). Signals bandlimited to 30 Hz unless noted."""
import sys; sys.path.insert(0, "/home/claude/tools")
from figlib import *
from tem import *
from scipy.integrate import solve_ivp
from scipy.interpolate import interp1d

Om = 2 * np.pi * 30; Tn = np.pi / Om
u = bandlimited(None, Om, 0.05, 0.35, amp=0.4, seed=3)
t = np.linspace(0, 0.4, 4001); m = (t > 0.08) & (t < 0.32); ms = t * 1000
b, kd = 1.0, 0.008
tk = iaf_encode(u, b, kd, 0, 0.4); G, sk = G_iaf(tk, Om); q = kd - b * np.diff(tk)
uh, c = decode(G, q, sk, Om, t); e1 = rel_err(u(t), uh, m)
kd2 = 2.5 * 0.6 * np.pi / Om; tk2 = iaf_encode(u, b, kd2, 0, 0.4); G2, sk2 = G_iaf(tk2, Om); q2 = kd2 - b * np.diff(tk2)
uh2, _ = decode(G2, q2, sk2, Om, t); e2 = rel_err(u(t), uh2, m)
print("IAF", len(tk), e1, "| few", len(tk2), e2)

def shade_edges(ax):
    ax.axvspan(0, 80, color=RULE, alpha=0.5, lw=0); ax.axvspan(320, 400, color=RULE, alpha=0.5, lw=0)

# ---------- opener: encode and decode ----------
fig, axs = plt.subplots(2, 1, figsize=(7.4, 4.4), sharex=True, gridspec_kw=dict(height_ratios=[1, 0.35], hspace=0.35))
axs[0].plot(ms, u(t), color=S1, lw=3.2, label="stimulus u(t)"); axs[0].plot(ms, uh, color=S2, lw=1.4, label="rebuilt from the spike times alone")
axs[0].legend(frameon=False, loc="lower right", fontsize=9.5); axs[0].set_ylim(-0.5, 0.48)
shade_edges(axs[0]); axs[0].set_ylabel("u"); axs[0].set_title("a  A 30 Hz bandlimited stimulus, and the decoder's reconstruction")
axs[1].plot(tk * 1000, np.zeros_like(tk), "|", ms=16, mew=1.6, color=INK); axs[1].set_yticks([])
axs[1].set_title(f"b  The {len(tk)} spike times of an integrate-and-fire neuron: all the decoder sees"); axs[1].set_xlabel("time (ms)")
axs[1].set_xlim(0, 400)
save(fig, "l6-0-encdec", "A bandlimited stimulus, its reconstruction from integrate-and-fire spike times overlaid, and the spike times")

# ---------- L6.1: sinc and a bandlimited signal as a sum of sincs ----------
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.4), gridspec_kw=dict(wspace=0.32))
tt = np.linspace(-0.08, 0.08, 1601)
axs[0].plot(tt * 1000, sinc_g(tt, Om) * Tn, color=S1)
for kk in range(-4, 5):
    if kk: axs[0].plot([kk * Tn * 1000], [0], "o", ms=4, color=INK)
axs[0].annotate("zeros every π/Ω = 16.7 ms", (2 * Tn * 1000, 0), xytext=(22, 0.72), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].set_title("a  The sinc g(t) = sin(Ωt)/(πt), scaled"); axs[0].set_xlabel("t (ms)")
t2 = np.linspace(0.0, 0.25, 2501)
rng = np.random.default_rng(7); cen = np.arange(0.05, 0.2001, Tn); a = rng.standard_normal(len(cen)) * 0.3
tot = np.zeros_like(t2)
for ak, ck in zip(a, cen):
    comp = ak * sinc_g(t2 - ck, Om) * Tn; tot += comp; axs[1].plot(t2 * 1000, comp, color=S2, lw=0.8, alpha=0.8)
axs[1].plot(t2 * 1000, tot, color=S1, lw=2.2); axs[1].plot(cen * 1000, a, "o", ms=5, color=INK)
axs[1].annotate("their sum:\nbandlimited", (125, tot[np.argmin(abs(t2 - 0.125))]), xytext=(196, 0.22), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[1].annotate("one sinc per sample", (50, 0.0), xytext=(150, -0.55), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[1].set_title("b  Shifted sincs through Nyquist-rate samples (dots)"); axs[1].set_xlabel("t (ms)")
save(fig, "l6-1-sinc", "The sinc function with zeros every Nyquist period, and a bandlimited signal built as a sum of shifted sincs")

# ---------- L6.2: IAF encoding and the interval bounds ----------
fig, axs = plt.subplots(3, 1, figsize=(7.2, 5.8), sharex=True, gridspec_kw=dict(height_ratios=[0.8, 1, 0.9], hspace=0.5))
axs[0].plot(ms, u(t), color=S1); axs[0].axhline(0.4, color=MUTED, lw=0.8, ls=(0, (4, 3))); axs[0].axhline(-0.4, color=MUTED, lw=0.8, ls=(0, (4, 3)))
axs[0].text(398, 0.42, "|u| ≤ c = 0.4", ha="right", fontsize=9); axs[0].set_title("a  Stimulus u, bias b = 1"); axs[0].set_ylabel("u")
dt = 1e-5; tg = np.arange(0, 0.4, dt); y = np.zeros_like(tg); v = u(tg) + b; acc = 0
for j in range(1, len(tg)):
    acc += 0.5 * (v[j-1] + v[j]) * dt
    if acc >= kd: acc -= kd
    y[j] = acc
axs[1].plot(tg * 1000, y * 1000, color=S2); axs[1].axhline(kd * 1000, color=MUTED, lw=0.8, ls=(0, (4, 3)))
axs[1].text(398, kd * 1000 + 0.3, "threshold κδ", ha="right", fontsize=9)
axs[1].set_title("b  Integrator: integrate u + b, fire and reset at the threshold"); axs[1].set_ylabel("∫(u + b) (ms)"); axs[1].set_ylim(0, 9.5)
mid = 0.5 * (tk[:-1] + tk[1:]) * 1000
axs[2].plot(mid, np.diff(tk) * 1000, "o", ms=4, color=S3)
lo, hi = kd / (b + 0.4) * 1000, kd / (b - 0.4) * 1000
axs[2].axhline(lo, color=MUTED, lw=0.8, ls=(0, (4, 3))); axs[2].axhline(hi, color=MUTED, lw=0.8, ls=(0, (4, 3)))
axs[2].axhline(Tn * 1000, color=INK, lw=1.0)
axs[2].text(398, hi + 0.3, f"upper bound κδ/(b − c) = {hi:.1f}", ha="right", fontsize=9)
axs[2].text(398, lo - 0.4, f"lower bound κδ/(b + c) = {lo:.1f}", ha="right", va="top", fontsize=9)
axs[2].text(398, Tn * 1000 + 0.3, "Nyquist period π/Ω = 16.7", ha="right", fontsize=9)
axs[2].set_ylim(3.5, 18.5); axs[2].set_title("c  Each interspike interval, against the bounds"); axs[2].set_ylabel("interval (ms)"); axs[2].set_xlabel("time (ms)")
axs[2].set_xlim(0, 400)
save(fig, "l6-2-iaf", "Stimulus, integrator ramping to threshold, and interspike intervals lying between the two bounds and below the Nyquist period")
print("intervals", np.diff(tk).min() * 1000, np.diff(tk).max() * 1000)

# ---------- L6.3: enough spikes vs too few ----------
fig, axs = plt.subplots(2, 1, figsize=(7.2, 4.8), sharex=True, gridspec_kw=dict(hspace=0.45))
for ax, tks, uhh, e, c_ in [(axs[0], tk, uh, e1, S2), (axs[1], tk2, uh2, e2, S2)]:
    ax.plot(ms, u(t), color=S1, lw=3.0); ax.plot(ms, uhh, color=c_, lw=1.4)
    ax.plot(tks * 1000, np.full_like(tks, -0.62), "|", ms=8, color=INK)
    shade_edges(ax); ax.set_ylim(-0.75, 0.6); ax.set_ylabel("u")
axs[0].set_title(f"a  κδ = 8 ms: {len(tk)} spikes, every interval below 16.7 ms; error {e1:.0e}".replace("e-0", "×10⁻"))
axs[1].set_title(f"b  Threshold raised 3×: {len(tk2)} spikes, intervals above the Nyquist period; error {e2:.0%}")
axs[1].set_xlabel("time (ms)"); axs[1].set_xlim(0, 400)
save(fig, "l6-3-recovery", "Stimulus and reconstruction with enough spikes, nearly identical, and with too few spikes, visibly wrong")

# ---------- L6.4: LIF: weights and the cost of ignoring the leak ----------
RC, R = 0.100, 1.0; C = RC / R; dl = 0.077
tkL = lif_encode(u, b, R, C, dl, 0, 0.4)
wL = lambda l, s: np.exp(-(tkL[l+1] - s) / RC)
GL, skL = G_weighted(tkL, Om, wL)
dL = np.diff(tkL); qL = C * (dl - b * R) + C * (b * R - 0.0) * np.exp(-dL / RC)
uhL, _ = decode(GL, qL, skL, Om, t); eL = rel_err(u(t), uhL, m)
Gw, skw = G_iaf(tkL, Om); qw = C * dl - b * dL
uhW, _ = decode(Gw, qw, skw, Om, t); eW = rel_err(u(t), uhW, m)
print("LIF spikes", len(tkL), "err LIF decoder", eL, "IAF decoder on LIF spikes", eW)
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.4), gridspec_kw=dict(wspace=0.32, width_ratios=[0.8, 1.2]))
l0 = len(tkL) // 2; s_ = np.linspace(tkL[l0], tkL[l0 + 1], 200)
axs[0].plot((s_ - tkL[l0]) * 1000, np.ones_like(s_), color=S2, lw=2); axs[0].plot((s_ - tkL[l0]) * 1000, wL(l0, s_), color=S1, lw=2)
axs[0].text(0.3, 1.04, "ideal IAF: every instant counts equally", fontsize=9.5)
axs[0].annotate("leaky: early input has\nleaked away by the spike", (1.5, wL(l0, tkL[l0] + 0.0015)), xytext=(1.0, 0.45), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].set_ylim(0, 1.15); axs[0].set_title("a  Weight on u within one interval"); axs[0].set_xlabel("time since the last spike (ms)")
axs[1].plot(ms, u(t), color=S1, lw=3.0); axs[1].plot(ms, uhL, color=S2, lw=1.3); axs[1].plot(ms, uhW, color=S3, lw=1.3)
axs[1].annotate(f"LIF decoder: error {eL:.0e}".replace("e-0", "×10⁻"), (200, uhL[np.argmin(abs(t - 0.2))]), xytext=(150, 0.52), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
k = np.argmax(np.abs(uhW - u(t)) * m); axs[1].annotate(f"leak ignored: error {eW:.0%}", (ms[k], uhW[k]), xytext=(90, -0.62), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
shade_edges(axs[1]); axs[1].set_ylim(-0.72, 0.65); axs[1].set_xlim(0, 400)
axs[1].set_title("b  Decoding LIF spikes, with and without the leak"); axs[1].set_xlabel("time (ms)")
save(fig, "l6-4-lif", "Weight on the stimulus within one interspike interval for the ideal and leaky IAF; reconstruction of LIF spikes with the LIF decoder and with the ideal-IAF decoder")

# ---------- L6.5: Hodgkin-Huxley as an encoder (ms units) ----------
thetas, psi = np.load("/home/claude/work/hh_iprc.npy"); T0p = 14.3354
psi_f = interp1d(np.concatenate([thetas, [T0p]]), np.concatenate([psi, [psi[0]]]), bounds_error=False, fill_value=0.0)
OmH = 2 * np.pi * 0.012  # 12 Hz in rad/ms
uH0 = bandlimited(None, OmH, 60, 340, amp=0.4, seed=5)
f = lambda tt, y: np.array(hh(tt, y, lambda _: 10.0)) + np.array([uH0(tt), 0, 0, 0])
f0 = lambda tt, y: hh(tt, y, lambda _: 10.0)
warm = solve_ivp(f0, (0, 300), y_rest, max_step=0.01, rtol=1e-9, atol=1e-9, dense_output=True)
tw = np.arange(250, 300, 0.001); Vw = warm.sol(tw)[0]
kk = np.where((Vw[1:-1] > Vw[:-2]) & (Vw[1:-1] >= Vw[2:]) & (Vw[1:-1] > 50))[0][0] + 1; y0 = warm.sol(tw[kk])
sol = solve_ivp(f, (0, 400), y0, max_step=0.005, rtol=1e-10, atol=1e-10, dense_output=True)
tq = np.arange(0, 400, 0.0005); Vq = sol.sol(tq)[0]
tkH = np.concatenate([[0.0], tq[1:-1][(Vq[1:-1] > Vq[:-2]) & (Vq[1:-1] >= Vq[2:]) & (Vq[1:-1] > 50)]])
GH, skH = G_weighted(tkH, OmH, lambda l, s: psi_f(s - tkH[l]))
qH = T0p - np.diff(tkH)
tH = np.linspace(0, 400, 4001); uhH, _ = decode(GH, qH, skH, OmH, tH, rcond=1e-6)
mH = (tH > 80) & (tH < 320); eH = rel_err(uH0(tH), uhH, mH)
print("HH spikes", len(tkH), "rel err", eH)
fig, axs = plt.subplots(2, 1, figsize=(7.2, 4.8), sharex=True, gridspec_kw=dict(hspace=0.45, height_ratios=[0.8, 1]))
tv = np.arange(0, 400, 0.02)
axs[0].plot(tv, sol.sol(tv)[0], color=INK, lw=0.7); axs[0].set_ylabel("V (mV)")
axs[0].set_title(f"a  Hodgkin-Huxley (I = 10 µA/cm²) with an added 12 Hz stimulus: {len(tkH)} spikes")
axs[1].plot(tH, uH0(tH), color=S1, lw=3.0); axs[1].plot(tH, uhH, color=S2, lw=1.4)
axs[1].axvspan(0, 80, color=RULE, alpha=0.5, lw=0); axs[1].axvspan(320, 400, color=RULE, alpha=0.5, lw=0)
axs[1].set_title(f"b  Stimulus, and its estimate from the spikes with the PIF decoder: error {eH:.0%}")
axs[1].set_ylabel("u (mV/ms)"); axs[1].set_xlabel("time (ms)"); axs[1].set_xlim(0, 400)
save(fig, "l6-5-hh", "Hodgkin-Huxley voltage under a small added stimulus, and the stimulus estimated from its spike times with the PIF decoder")

# ---------- L6.6: ASDM ----------
kdA = 0.004
tr = asdm_encode(u, b, kdA, 0, 0.4); GA, skA = G_iaf(tr, Om)
qA = np.array([(-1)**(k + 1) * (2 * kdA - b * (tr[k+1] - tr[k])) for k in range(len(tr) - 1)])
uhA, _ = decode(GA, qA, skA, Om, t); eA = rel_err(u(t), uhA, m)
uhAw, _ = decode(GA, -qA, skA, Om, t)
print("ASDM", len(tr), eA)
fig, axs = plt.subplots(2, 1, figsize=(7.2, 4.6), sharex=True, gridspec_kw=dict(hspace=0.45, height_ratios=[0.6, 1]))
tg = np.arange(0, 0.4, 1e-5); z = np.zeros_like(tg)
for k in range(len(tr)):
    z[tg >= tr[k]] = b if k % 2 == 0 else -b
z[tg < tr[0]] = -b
axs[0].plot(tg * 1000, z, color=S3, lw=1.2); axs[0].set_yticks([-1, 1]); axs[0].set_title(f"a  Trigger output z = ±b: {len(tr)} trigger times"); axs[0].set_ylabel("z")
axs[1].plot(ms, u(t), color=S1, lw=3.0); axs[1].plot(ms, uhA, color=S2, lw=1.4); axs[1].plot(ms, uhAw, color=S3, lw=1.0, ls=(0, (4, 2)))
axs[1].annotate("parity guessed wrong: the decoder returns −u", (180, uhAw[np.argmin(abs(t - 0.18))]), xytext=(150, 0.5), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
shade_edges(axs[1]); axs[1].set_ylim(-0.6, 0.62)
axs[1].set_title(f"b  Stimulus and its reconstruction from the trigger times: error {eA:.0e}".replace("e-0", "×10⁻")); axs[1].set_xlabel("time (ms)"); axs[1].set_xlim(0, 400)
save(fig, "l6-6-asdm", "ASDM trigger output, and the stimulus reconstructed from the trigger times; with the wrong parity the result is minus u")

# ---------- L6.7: FM zero crossings are IAF spikes ----------
omega, eta = 2 * np.pi * 120, 2 * np.pi * 60
tf = np.linspace(0, 0.1, 100001); dtf = tf[1] - tf[0]
U = np.concatenate([[0], np.cumsum(0.5 * (u(tf[1:]) + u(tf[:-1])) * dtf)])
yfm = np.sin(omega * tf + eta * U)
zc = tf[1:][(np.sign(yfm[1:]) != np.sign(yfm[:-1])) & (tf[1:] > 1e-4)]
tkF = iaf_encode(u, omega / eta, np.pi / eta, 0, 0.1, dt=1e-6, y0=0.0)
print("FM zeros", len(zc), "IAF spikes", len(tkF), "max diff", np.abs(zc[:len(tkF)] - tkF[:len(zc)]).max() if len(zc) else None)
fig, axs = plt.subplots(2, 1, figsize=(7.2, 4.2), sharex=True, gridspec_kw=dict(hspace=0.45))
axs[0].plot(tf * 1000, yfm, color=S1, lw=1.0); axs[0].plot(zc * 1000, np.zeros_like(zc), "o", ms=4, color=INK)
axs[0].set_title("a  FM signal sin(ωt + η∫u): its zero crossings (dots)"); axs[0].set_ylabel("y")
axs[1].plot(tkF * 1000, np.zeros_like(tkF), "|", ms=16, mew=1.6, color=S2); axs[1].set_yticks([])
axs[1].set_title("b  Spikes of an IAF neuron with b = ω/η and κδ = π/η, same input: the same times")
axs[1].set_xlabel("time (ms)"); axs[1].set_xlim(0, 100)
save(fig, "l6-7-fm", "FM waveform with its zero crossings, and the spikes of the matching integrate-and-fire neuron at the same times")
