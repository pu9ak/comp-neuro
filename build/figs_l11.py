"""Figures for guide 4, Lecture 11 (identification with trigonometric polynomials)."""
import sys; sys.path.insert(0, "/home/claude/tools")
from figlib import *
from tem import sinc_g, asdm_encode
import numpy as np

def setup(L, fband):
    Om = 2 * np.pi * fband; T = 2 * np.pi * L / Om
    e = lambda l, t: np.exp(1j * l * Om * np.asarray(t) / L) / np.sqrt(T)
    return Om, T, e
def coeffs_of(f, L, T, e, n=8001):
    t = np.linspace(0, T, n, endpoint=False); dt = T / n
    return np.array([np.sum(f(t) * np.conj(e(l, t))) * dt for l in range(-L, L + 1)])
def poly(c, L, e):
    return lambda t: np.real(sum(c[l + L] * e(l, t) for l in range(-L, L + 1)))
def rand_coeffs(L, rng, zero=()):
    c = np.zeros(2 * L + 1, complex); c[L] = rng.standard_normal() * 0.3
    for l in range(1, L + 1):
        z = 0 if l in zero else (rng.standard_normal() + 1j * rng.standard_normal()) * 0.3
        c[L + l] = z; c[L - l] = np.conj(z)
    return c
def iaf_times(v, b, Cd, T, dt=1e-6):
    t = np.arange(0, T, dt); vv = v(t) + b; y = 0.0; out = [0.0]
    for j in range(1, len(t)):
        yn = y + 0.5 * (vv[j-1] + vv[j]) * dt
        if yn >= Cd: out.append(t[j-1] + (Cd - y) / (yn - y) * dt); yn -= Cd
        y = yn
    return np.array(out)
def int_e(l, a, bnd, Om, L, T):
    if l == 0: return (bnd - a) / np.sqrt(T)
    return L * (np.exp(1j * l * Om * bnd / L) - np.exp(1j * l * Om * a / L)) / (1j * l * Om * np.sqrt(T))
def Phi_rows(uc, tk, Om, L, T):
    rows = []
    for k in range(len(tk) - 1):
        rows.append([np.sqrt(T) * uc[l + L] * int_e(l, tk[k], tk[k+1], Om, L, T) for l in range(-L, L + 1)])
    return np.array(rows)

hfun = lambda t: np.where((t >= 0) & (t <= 0.1), 40 * t * np.exp(-t / 0.015) * np.cos(2 * np.pi * 18 * t), 0.0)

# ---------- opener and L11.1 ----------
L, fb = 5, 25.0; Om, T, e = setup(L, fb); rng = np.random.default_rng(2)
uc = rand_coeffs(L, rng); u = poly(uc, L, e)
t2 = np.linspace(0, 2 * T, 1601)
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.2), gridspec_kw=dict(wspace=0.3, width_ratios=[1.4, 1]))
axs[0].plot(t2 * 1000, u(t2), color=S1); axs[0].axvline(T * 1000, color=MUTED, lw=0.8, ls=(0, (4, 3)))
axs[0].set_title("a  L = 5: repeats every T = 200 ms"); axs[0].set_xlabel("time (ms)")
ls = np.arange(-L, L + 1); fr = ls * fb / L
axs[1].vlines(fr, 0, np.abs(uc), color=S1, lw=2); axs[1].plot(fr, np.abs(uc), "o", ms=5, color=S1)
axs[1].set_title("b  Spectrum: 2L + 1 = 11 lines"); axs[1].set_xlabel("frequency (Hz)"); axs[1].set_ylabel("|u_l|")
save(fig, "l11-0-trig", "A periodic signal with eleven harmonics over two periods, and its line spectrum")
tk_ = np.linspace(-T, T, 2001)
D = np.real(sum(e(l, tk_) * np.conj(e(l, 0.0)) for l in range(-L, L + 1)))
fig, ax = plt.subplots(figsize=(7.2, 3.0))
ax.plot(tk_ * 1000, sinc_g(tk_, Om), color=S2, lw=1.4); ax.plot(tk_ * 1000, D, color=S1, lw=2.2)
ax.annotate("Dirichlet kernel K(t, 0): repeats every T", (T * 1000 * 0.98, D[np.argmin(abs(tk_ - T * 0.98))]), xytext=(20, 44), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
ax.annotate("sinc with the same bandwidth: does not repeat", (-T * 1000 * 0.97, sinc_g(np.array([-T * 0.97]), Om)[0]), xytext=(-200, 33), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
ax.set_xlabel("t (ms)"); ax.set_title("The kernel that reads off a value, for periodic and for bandlimited signals")
save(fig, "l11-1-dirichlet", "Dirichlet kernel, periodic, overlaid on the sinc kernel of the same bandwidth")

# ---------- L11.2: convolution is diagonal ----------
hc = coeffs_of(hfun, L, T, e)
fig, axs = plt.subplots(3, 1, figsize=(7.0, 4.8), sharex=True, gridspec_kw=dict(hspace=0.55))
for ax, vals, c, ttl in [(axs[0], np.abs(uc), S1, "a  Stimulus coefficients |u_l| (known)"), (axs[1], np.abs(hc), S2, "b  Filter coefficients |h_l| (unknown)"),
                         (axs[2], np.abs(np.sqrt(T) * uc * hc), S3, "c  Their product √T·|u_l h_l|: the coefficients of u * h")]:
    ax.vlines(ls, 0, vals, color=c, lw=2); ax.plot(ls, vals, "o", ms=5, color=c); ax.set_title(ttl); ax.set_yticks([])
axs[2].set_xlabel("harmonic l"); axs[2].set_xticks(ls)
save(fig, "l11-2-diagonal", "Stimulus coefficients, filter coefficients, and their product, which are the coefficients of the filtered signal")

# ---------- L11.3: one I/O pair; missing harmonic ----------
b, Cd = 1.0, 0.01
res = {}
for name, ucx in [("full", uc), ("miss3", rand_coeffs(L, np.random.default_rng(2), zero=(3,)))]:
    vfun = lambda t, ucx=ucx: np.real(np.sqrt(T) * sum(ucx[l + L] * hc[l + L] * e(l, t) for l in range(-L, L + 1)))
    tk = iaf_times(vfun, b, Cd, T); P = Phi_rows(ucx, tk, Om, L, T); q = Cd - b * np.diff(tk)
    hest = np.linalg.pinv(P, rcond=1e-10) @ q; res[name] = (hest, np.linalg.matrix_rank(P, tol=1e-8 * np.abs(P).max()), len(tk))
    print(name, "spikes", len(tk), "rank", res[name][1], "err", np.linalg.norm(hest - hc) / np.linalg.norm(hc))
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.2), gridspec_kw=dict(wspace=0.15), sharey=True)
for ax, key, ttl in [(axs[0], "full", "a  All harmonics present"), (axs[1], "miss3", "b  Harmonic 3 missing")]:
    hest, rk, n = res[key]
    ax.vlines(ls, 0, np.abs(hc), color=S1, lw=6, alpha=0.5); ax.plot(ls, np.abs(hest), "o", ms=6, color=S2)
    ax.set_title(f"{ttl}: rank {rk} of 11"); ax.set_xlabel("harmonic l"); ax.set_xticks(ls)
axs[0].set_ylabel("|h_l|")
axs[1].annotate("h_±3 come out as 0", (3, 0), xytext=(-1.5, np.abs(hc).max() * 0.85), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
save(fig, "l11-3-onepair", "True and identified filter coefficients from one period: all match when the stimulus has every harmonic; harmonic 3 is lost when the stimulus lacks it")

# ---------- L11.4: several trials (L = 12) ----------
L4 = 12; Om4, T4, e4 = setup(L4, fb); hc4 = coeffs_of(hfun, L4, T4, e4); ls4 = np.arange(-L4, L4 + 1)
rows, qs, ranks, errs = [], [], [], []
for i in range(6):
    ucx = rand_coeffs(L4, np.random.default_rng(100 + i))
    vfun = lambda t, ucx=ucx: np.real(np.sqrt(T4) * sum(ucx[l + L4] * hc4[l + L4] * e4(l, t) for l in range(-L4, L4 + 1)))
    tk = iaf_times(vfun, 1.0, 1 / 23, T4, dt=2e-6)
    rows.append(Phi_rows(ucx, tk, Om4, L4, T4)); qs.append(1 / 23 - np.diff(tk))
    P = np.vstack(rows); q = np.concatenate(qs)
    ranks.append(np.linalg.matrix_rank(P, tol=1e-8 * np.abs(P).max())); hest = np.linalg.pinv(P, rcond=1e-10) @ q
    errs.append(np.linalg.norm(hest - hc4) / np.linalg.norm(hc4))
print("L11.4 ranks", ranks, "errs", np.round(errs, 6), "spikes per trial ~", len(tk))
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.2), gridspec_kw=dict(wspace=0.32))
nn = np.arange(1, 7)
axs[0].plot(nn, ranks, "o-", color=S1, ms=5); axs[0].axhline(2 * L4 + 1, color=INK, lw=1); axs[0].text(6, 2 * L4 + 1.6, "2L + 1 = 25 unknowns", ha="right", fontsize=9)
axs[0].set_ylim(0, 29); axs[0].set_xlabel("number of trials N"); axs[0].set_ylabel("rank of Φ"); axs[0].set_title(f"a  Each trial adds rows (≈{len(tk)} spikes each)")
axs[1].semilogy(nn, errs, "o-", color=S2, ms=5); axs[1].set_xlabel("number of trials N"); axs[1].set_ylabel("error in h"); axs[1].set_title("b  Error drops once the rank is full")
save(fig, "l11-4-trials", "Rank of the measurement matrix and identification error against the number of trials, for 25 unknown coefficients")

# ---------- L11.5: MISO, two filters, one ASDM ----------
h2fun = lambda t: np.where((t >= 0) & (t <= 0.1), 30 * t * np.exp(-t / 0.02) * np.sin(2 * np.pi * 9 * t), 0.0)
hcA, hcB = hc, coeffs_of(h2fun, L, T, e); htrue = np.concatenate([hcA, hcB])
rows, qs, ranks5, errs5 = [], [], [], []
kd, bA = 0.00032, 0.08
for i in range(4):
    uA = rand_coeffs(L, np.random.default_rng(200 + i)); uB = rand_coeffs(L, np.random.default_rng(300 + i))
    vfun = lambda t, uA=uA, uB=uB: np.real(np.sqrt(T) * sum((uA[l + L] * hcA[l + L] + uB[l + L] * hcB[l + L]) * e(l, t) for l in range(-L, L + 1)))
    tr = asdm_encode(vfun, bA, kd, 0, T, dt=2e-6)
    PA = Phi_rows(uA, tr, Om, L, T); PB = Phi_rows(uB, tr, Om, L, T)
    rows.append(np.hstack([PA, PB])); qs.append(np.array([(-1)**(k + 1) * (2 * kd - bA * (tr[k+1] - tr[k])) for k in range(len(tr) - 1)]))
    P = np.vstack(rows); q = np.concatenate(qs)
    ranks5.append(np.linalg.matrix_rank(P, tol=1e-8 * np.abs(P).max())); hest = np.linalg.pinv(P, rcond=1e-10) @ q
    errs5.append(np.linalg.norm(hest - htrue) / np.linalg.norm(htrue))
print("MISO ranks", ranks5, "errs", np.round(errs5, 6), "meas per trial", len(tr) - 1)
tt = np.linspace(0, T, 801)
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.3), gridspec_kw=dict(wspace=0.32, width_ratios=[0.8, 1.2]))
axs[0].plot(range(1, 5), ranks5, "o-", color=S1, ms=5); axs[0].axhline(2 * (2 * L + 1), color=INK, lw=1); axs[0].text(4, 22.6, "M(2L + 1) = 22", ha="right", fontsize=9)
axs[0].set_ylim(0, 25); axs[0].set_xticks(range(1, 5)); axs[0].set_xlabel("number of trials N"); axs[0].set_ylabel("rank of Φ"); axs[0].set_title(f"a  One trial: {len(tr) - 1} rows, rank {ranks5[0]}")
pA, pB = poly(hcA, L, e), poly(hcB, L, e); qA, qB = poly(hest[:2 * L + 1], L, e), poly(hest[2 * L + 1:], L, e)
axs[1].plot(tt * 1000, pA(tt), color=S1, lw=3.0, label="filter 1 (in-band)"); axs[1].plot(tt * 1000, qA(tt), color=INK, lw=1.0, ls=(0, (4, 2)))
axs[1].plot(tt * 1000, pB(tt), color=S2, lw=3.0, label="filter 2 (in-band)"); axs[1].plot(tt * 1000, qB(tt), color=INK, lw=1.0, ls=(0, (4, 2)), label=f"identified from 4 trials: error {sci(errs5[-1])}")
axs[1].legend(frameon=False, fontsize=9, loc="lower right"); axs[1].set_ylim(-0.28, 0.24); axs[1].set_xlabel("time (ms)"); axs[1].set_title("b  Both filters, from one neuron's spikes")
save(fig, "l11-5-miso", "Rank against trials for two filters feeding one neuron; both filters identified from four trials")

# ---------- L11.6: spike trains as inputs ----------
L6, fb6 = 20, 100.0; Om6, T6, e6 = setup(L6, fb6)
hs = lambda t: np.where((t >= 0) & (t <= 0.05), 60 * t * np.exp(-t / 0.006), 0.0)
sk = np.sort(np.random.default_rng(5).uniform(0, T6, 9))
tt6 = np.linspace(0, T6, 2001)
sl = np.array([np.sum(np.conj(e6(l, sk))) for l in range(-L6, L6 + 1)])
PsK = np.real(sum(sl[l + L6] * e6(l, tt6) for l in range(-L6, L6 + 1)))
hc6 = coeffs_of(hs, L6, T6, e6)
approx = np.real(np.sqrt(T6) * sum(hc6[l + L6] * sl[l + L6] * e6(l, tt6) for l in range(-L6, L6 + 1)))
true = sum(hs(np.mod(tt6 - s, T6)) for s in sk)
fig, axs = plt.subplots(2, 1, figsize=(7.2, 4.6), sharex=True, gridspec_kw=dict(hspace=0.45))
axs[0].plot(tt6 * 1000, PsK, color=S2, lw=1.2); axs[0].plot(sk * 1000, np.zeros_like(sk), "|", ms=16, mew=2, color=INK)
axs[0].set_title("a  Presynaptic spikes (ticks), each replaced by a Dirichlet kernel: Σ K(·, s_k)")
axs[1].plot(tt6 * 1000, true, color=S1, lw=3.0, label="what the dendrite gets: Σ h(t − s_k)"); axs[1].plot(tt6 * 1000, approx, color=S2, lw=1.3, label="the trigonometric-polynomial version, L = 20")
axs[1].legend(frameon=False, fontsize=9, loc="upper right"); axs[1].set_xlabel("time (ms)"); axs[1].set_title("b  Filtered spike train, exact and projected")
print("L11.6 rel err", np.sqrt(np.mean((true - approx)**2) / np.mean(true**2)))
save(fig, "l11-6-spikes", "Spike train replaced by a sum of Dirichlet kernels; the filtered spike train and its trigonometric-polynomial approximation")
