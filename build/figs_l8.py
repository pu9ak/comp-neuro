"""Figures for guide 3, Lecture 8 (population encoding of audio)."""
import sys; sys.path.insert(0, "/home/claude/tools")
from figlib import *
from tem import *
from scipy.interpolate import interp1d
from scipy.signal import fftconvolve

Om = 2 * np.pi * 40; Tn = np.pi / Om        # 40 Hz, Nyquist rate 80/s
T1 = 0.6
u = bandlimited(None, Om, 0.06, T1 - 0.06, amp=0.3, seed=11)
t = np.linspace(0, T1, 6001); m = (t > 0.1) & (t < T1 - 0.1); ms = t * 1000
rng = np.random.default_rng(4); N = 8
alpha = np.sort(rng.uniform(0, 0.030, N)); b, kd = 1.0, 0.045

# ---------- delay population (exact G) ----------
spk = [iaf_encode(lambda x, a=a: u(x - a), b, kd, 0, T1) for a in alpha]
def decode_pop(idx):
    rows, qs, cols = [], [], []
    for i in idx:
        tk = spk[i]; rows.append((i, tk)); qs.append(kd - b * np.diff(tk))
    blocks = []
    for i, tki in rows:
        row = []
        for j, tkj in rows:
            sj = 0.5 * (tkj[:-1] + tkj[1:]); sh = sj + alpha[i] - alpha[j]
            row.append((Si(Om * (tki[1:, None] - sh[None, :])) - Si(Om * (tki[:-1, None] - sh[None, :]))) / np.pi)
        blocks.append(np.hstack(row))
    Gp = np.vstack(blocks); qp = np.concatenate(qs)
    c = np.linalg.pinv(Gp, rcond=1e-8) @ qp
    uh = np.zeros_like(t); off = 0
    for j, tkj in rows:
        sj = 0.5 * (tkj[:-1] + tkj[1:]); n = len(sj)
        uh += (c[off:off + n][None, :] * sinc_g(t[:, None] - sj[None, :] + alpha[j], Om)).sum(1); off += n
    return uh
rates = [len(s) / T1 for s in spk]
uh_all = decode_pop(range(N)); e_all = rel_err(u(t), uh_all, m)
singles = [(rel_err(u(t), decode_pop([i]), m), i) for i in range(N)]; e1, i1 = min(singles)
uh1 = decode_pop([i1])
errN = [rel_err(u(t), decode_pop(range(k)), m) for k in range(1, N + 1)]
print("rates", np.round(rates, 1), "all err", e_all, "best single", e1, "errN", np.round(errN, 4))

fig, axs = plt.subplots(2, 1, figsize=(7.2, 5.2), sharex=True, gridspec_kw=dict(hspace=0.4, height_ratios=[0.9, 1]))
for i in range(N):
    axs[0].plot(spk[i] * 1000, np.full_like(spk[i], i + 1), "|", ms=9, mew=1.4, color=S1 if i != i1 else S2)
axs[0].set_yticks(range(1, N + 1)); axs[0].set_ylabel("neuron"); axs[0].set_ylim(0.3, N + 0.7)
axs[0].set_title(f"a  8 neurons, each a delayed copy of u into an IAF: about {np.mean(rates):.0f} spikes/s each (Nyquist: 80/s)")
axs[1].plot(ms, u(t), color=S1, lw=3.0, label="stimulus u (40 Hz)")
axs[1].plot(ms, uh1, color=S3, lw=1.0, ls=(0, (4, 2)), label=f"best single neuron alone: error {e1:.0%}")
axs[1].plot(ms, uh_all, color=S2, lw=1.4, label=f"all 8 decoded together: error {sci(e_all)}")
axs[1].axvspan(0, 100, color=RULE, alpha=0.5, lw=0); axs[1].axvspan(500, 600, color=RULE, alpha=0.5, lw=0)
axs[1].legend(frameon=False, fontsize=9, loc="lower right"); axs[1].set_ylim(-0.75, 0.45)
axs[1].set_title("b  Recovery"); axs[1].set_xlabel("time (ms)"); axs[1].set_xlim(0, 600)
save(fig, "l8-3-population", "Spike rasters of eight slow neurons with delayed inputs; reconstruction from the best single neuron fails, from all eight together succeeds")

# ---------- L8.4: guaranteed rate vs neuron count ----------
guar = np.cumsum([(b - 0.3 * 1.0) / kd] * N)   # ||h||_1 = 1 for a delay
actual = np.cumsum(rates)
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.4), gridspec_kw=dict(wspace=0.34))
nn = np.arange(1, N + 1)
axs[0].plot(nn, guar, "o-", color=S1, ms=5, lw=1.6, label="guaranteed: Σ (b − c‖h‖₁)/κδ")
axs[0].plot(nn, actual, "s-", color=S2, ms=5, lw=1.6, label="actual spikes/s")
axs[0].axhline(Om / np.pi, color=INK, lw=1.0); axs[0].text(8, Om / np.pi - 8, "Nyquist rate Ω/π = 80/s", fontsize=9, ha="right", va="top")
axs[0].legend(frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(0, 0.88)); axs[0].set_xlabel("number of neurons N"); axs[0].set_ylabel("population rate (/s)")
axs[0].set_title("a  The population's rate grows with N")
axs[1].semilogy(nn, errN, "o-", color=S1, ms=5, lw=1.6); axs[1].axhline(0.01, color=MUTED, lw=0.8, ls=(0, (4, 3)))
axs[1].text(8, 0.012, "1%", ha="right", fontsize=9)
axs[1].set_xlabel("number of neurons N"); axs[1].set_ylabel("recovery error"); axs[1].set_title("b  Error drops once the population passes Nyquist")
save(fig, "l8-4-rate", "Guaranteed and actual population spike rate against the number of neurons, crossing the Nyquist rate; recovery error falling with the number of neurons")

# ---------- L8.1: a cochlear-style gammatone bank (audio frequencies) ----------
def gt_resp(f, fc, bw, n=4):
    # magnitude response of a 4th-order gammatone (sum of two shifted gamma terms)
    return (1 + ((f - fc) / bw)**2)**(-n / 2) + (1 + ((f + fc) / bw)**2)**(-n / 2)
fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.4), gridspec_kw=dict(wspace=0.3, width_ratios=[1.3, 1]))
ff = np.logspace(np.log10(80), np.log10(12000), 1500)
fcs = np.logspace(np.log10(200), np.log10(8000), 8)
for k, fc in enumerate(fcs):
    erb = 24.7 * (4.37 * fc / 1000 + 1); r = gt_resp(ff, fc, 1.019 * erb); axs[0].plot(ff, r / r.max(), color=S1, lw=1.3)
axs[0].set_xscale("log"); axs[0].set_xlabel("frequency (Hz, log scale)"); axs[0].set_ylabel("gain")
axs[0].set_title("a  Eight places, eight bandpass filters")
axs[0].text(200, 1.06, "apex: low", fontsize=9, ha="center"); axs[0].text(8000, 1.06, "base: high", fontsize=9, ha="center"); axs[0].set_ylim(0, 1.15)
tt = np.linspace(0, 0.012, 1200)
for fc, c_, dy in [(500, S1, 0), (2000, S2, -1.3)]:
    erb = 24.7 * (4.37 * fc / 1000 + 1); bwp = 1.019 * erb
    hh_ = tt**3 * np.exp(-2 * np.pi * bwp * tt) * np.cos(2 * np.pi * fc * tt); axs[1].plot(tt * 1000, hh_ / np.abs(hh_).max() + dy, color=c_, lw=1.0)
    axs[1].text(11.8, dy + 0.45, f"{fc} Hz", ha="right", fontsize=9.5)
axs[1].set_yticks([]); axs[1].set_xlabel("time (ms)"); axs[1].set_title("b  Two impulse responses")
save(fig, "l8-1-cochlea", "Frequency responses of eight gammatone filters spaced along the cochlea from low to high frequency; impulse responses at 500 and 2000 Hz")

# ---------- L8.2: one neuron's sampling function with a delay filter ----------
fig, ax = plt.subplots(figsize=(7.2, 3.2))
tk = spk[0]; l0 = len(tk) // 2; a_, bb_ = tk[l0], tk[l0 + 1]; aj = 0.020
x = np.linspace(a_ - 0.06, bb_ + 0.06, 1201)
box = ((x >= a_) & (x <= bb_)).astype(float)
chi = (Si(Om * (x - a_)) - Si(Om * (x - bb_))) / np.pi
phi = (Si(Om * (x + aj - a_)) - Si(Om * (x + aj - bb_))) / np.pi
ax.fill_between((x - a_) * 1000, box, 0, color=S2, alpha=0.3, lw=0)
ax.plot((x - a_) * 1000, chi / chi.max(), color=S3, lw=1.4); ax.plot((x - a_) * 1000, phi / phi.max(), color=S1, lw=2.2)
ax.annotate("the neuron's interval", ((bb_ - a_) * 500, 1.0), xytext=(30, 1.12), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
ax.annotate("χ_k: what it measures of v = u(· − α)", (25, chi[np.argmin(abs(x - a_ - 0.025))] / chi.max()), xytext=(38, 0.55), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
ax.annotate("φ_k = h̃ * χ_k: what it measures of u,\nshifted 20 ms earlier", (-10, phi[np.argmin(abs(x - a_ + 0.010))] / phi.max()), xytext=(-62, 0.95), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
ax.set_ylim(-0.3, 1.3); ax.set_xlabel("time from t_k (ms)"); ax.set_title("A neuron behind a 20 ms delay filter: its sampling function moves 20 ms earlier")
save(fig, "l8-2-phi", "A neuron's interval, its sampling function for the filtered signal, and the sampling function for the stimulus itself shifted earlier by the filter's delay")

# ---------- L8.5: gammatone bank on a 40 Hz stimulus, numerical G and the tolerance ----------
dt = 2e-4; lag = np.arange(-0.5, 0.5 + dt / 2, dt); gl = sinc_g(lag, Om)
th = np.arange(0, 0.4, dt); fcs2 = np.linspace(6, 45, 8); bw2 = 6.0
H = []
for fc in fcs2:
    hh_ = th**3 * np.exp(-2 * np.pi * bw2 * th) * np.cos(2 * np.pi * fc * th)
    Hf = np.abs(np.fft.rfft(hh_, 1 << 16)) * dt; hh_ /= Hf.max(); H.append(hh_)
tg = np.arange(-0.5, T1 + 0.5, dt); ug = u(tg)
spkG, psiF, Kc = [], [], {}
for j, hh_ in enumerate(H):
    v = fftconvolve(ug, hh_)[:len(tg)] * dt; vf = interp1d(tg, v)
    spkG.append(iaf_encode(lambda x, vf=vf: vf(x), b, kd, 0, T1, dt=2e-5))
    pj = fftconvolve(gl, hh_[::-1])[len(hh_) - 1:len(hh_) - 1 + len(lag)] * dt
    psiF.append(interp1d(lag, pj, bounds_error=False, fill_value=0.0))
    for i, hi in enumerate(H):
        K = fftconvolve(pj, hi)[:len(lag)] * dt
        Kc[(i, j)] = interp1d(lag, np.concatenate([[0], np.cumsum(0.5 * (K[1:] + K[:-1]) * dt)]), bounds_error=False, fill_value=(0, np.trapezoid(K, lag)))
blocks = []
for i in range(8):
    tki = spkG[i]; row = []
    for j in range(8):
        sj = 0.5 * (spkG[j][:-1] + spkG[j][1:]); row.append(Kc[(i, j)](tki[1:, None] - sj[None, :]) - Kc[(i, j)](tki[:-1, None] - sj[None, :]))
    blocks.append(np.hstack(row))
GG = np.vstack(blocks); qG = np.concatenate([kd - b * np.diff(s) for s in spkG])
res = {}
for rc in [1e-10, 1e-6]:
    c = np.linalg.pinv(GG, rcond=rc) @ qG; uh = np.zeros_like(t); off = 0
    for j in range(8):
        sj = 0.5 * (spkG[j][:-1] + spkG[j][1:]); n = len(sj); uh += (c[off:off + n][None, :] * psiF[j](t[:, None] - sj[None, :])).sum(1); off += n
    res[rc] = (rel_err(u(t), uh, m), uh)
print("gammatone spikes", [len(s) for s in spkG], "errs", {k: v[0] for k, v in res.items()})
fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.5), gridspec_kw=dict(wspace=0.3, width_ratios=[0.9, 1.3]))
ff = np.fft.rfftfreq(1 << 16, dt)
for hh_ in H:
    axs[0].plot(ff, np.abs(np.fft.rfft(hh_, 1 << 16)) * dt, color=S1, lw=1.2)
axs[0].axvspan(0, 40, color=RULE, alpha=0.6, lw=0); axs[0].text(20, 1.07, "stimulus band, 0–40 Hz", ha="center", fontsize=9)
axs[0].set_xlim(0, 70); axs[0].set_ylim(0, 1.15); axs[0].set_xlabel("frequency (Hz)"); axs[0].set_ylabel("gain"); axs[0].set_title("a  8 gammatone filters, 6–45 Hz")
axs[1].plot(ms, u(t), color=S1, lw=3.0, label="stimulus")
axs[1].plot(ms, res[1e-10][1], color=S3, lw=0.9, label=f"tolerance 10⁻¹⁰: error {res[1e-10][0]:.0%}")
axs[1].plot(ms, res[1e-6][1], color=S2, lw=1.4, label=f"tolerance 10⁻⁶: error {res[1e-6][0]:.1%}")
axs[1].axvspan(0, 100, color=RULE, alpha=0.5, lw=0); axs[1].axvspan(500, 600, color=RULE, alpha=0.5, lw=0)
axs[1].legend(frameon=False, fontsize=9, loc="lower right"); axs[1].set_ylim(-0.75, 0.45); axs[1].set_xlim(0, 600)
axs[1].set_title("b  Recovery from the 8 spike trains"); axs[1].set_xlabel("time (ms)")
save(fig, "l8-5-gammatone", "Frequency responses of eight gammatone filters covering the stimulus band; recovery with a strict and a looser pseudo-inverse tolerance")
