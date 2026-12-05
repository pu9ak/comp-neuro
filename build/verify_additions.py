"""Checks for the December 2026 additions to guides 1 and 2 (material from the course's interactive
textbook, BMEBW4020-2026, and book chapters 4 and 6):

  R*  threshold-insensitive decoding (book §6.6, Lemmas 18-19)               -> guide 2, card L6.8
  L*  the Lebesgue amplitude sampler (L6 slide 42, book §6.7.1)              -> guide 2, card L6.7
  H*  Hodgkin-Huxley decoding beyond one iPRC: conditional iPRCs             -> guide 2, card L6.5
  N*  the iPRC depends on the bias current; dT/dI = -int phi; PIF error      -> guide 1, card L4.6

Encoders are simulated directly; decoders use only spike times (or level-crossing samples).
The stimulus and encoders of section R/L are those of guide 2's verify_g2.py.
Run:  python3 verify_additions.py     (NumPy, SciPy; a few minutes)
"""
import os, pickle
import numpy as np
from scipy.special import sici
from g5_common import hh_step, hh_cycle_start

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_out")
os.makedirs(OUT, exist_ok=True)
R = {}
results = []


def check(cid, claim, ok, note=""):
    results.append(bool(ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {cid}: {claim}" + (f"  -> {note}" if note else ""))


# =====================================================================================
# guide 2's test stimulus: bandlimited to 30 Hz, |u| <= 0.4, on [0, 1.2] s
# =====================================================================================
rng = np.random.default_rng(7)
F = 30.0
OM = 2 * np.pi * F
TN = np.pi / OM
T0, T1 = 0.0, 1.2
nodes = np.arange(-20, int(T1 / TN) + 20) * TN
coef = rng.uniform(-1, 1, len(nodes))
g = lambda t: OM / np.pi * np.sinc(OM * t / np.pi)
u_raw = lambda t: (coef[None, :] * np.sinc((np.atleast_1d(t)[:, None] - nodes[None, :]) / TN)).sum(1)
dt = 2e-6
tt = np.arange(T0, T1, dt)
C_BOUND = 0.4
uu = u_raw(tt); SCALE = C_BOUND / np.abs(uu).max(); uu = uu * SCALE
u = lambda t: SCALE * u_raw(t)
Ucum = np.concatenate(([0.0], np.cumsum((uu[1:] + uu[:-1]) / 2 * dt)))
Si = lambda x: sici(x)[0]
Gint = lambda a, b, s: (Si(OM * (b - s)) - Si(OM * (a - s))) / np.pi      # int_a^b g(x - s) dx
te = np.linspace(0.25, 0.95, 1500)


def interior_err(t_eval, u_hat, lo=0.3, hi=0.9):
    m = (t_eval > lo) & (t_eval < hi)
    return np.sqrt(np.mean((u(t_eval[m]) - u_hat[m]) ** 2)) / np.sqrt(np.mean(u(t_eval[m]) ** 2))


def synth(c, s):
    return (c[None, :] * g(te[:, None] - s[None, :])).sum(1)


def iaf_encode(b, kd_seq):
    """Ideal IAF; kd_seq(k) is kappa*delta for the k-th spike (constant or random)."""
    acc = Ucum + b * (tt - T0)
    out = []; base = 0.0; k = 0
    while True:
        kd = kd_seq(k)
        j = np.searchsorted(acc, base + kd, side="left")
        if j >= len(acc): break
        frac = (base + kd - acc[j - 1]) / (acc[j] - acc[j - 1])
        out.append(tt[j - 1] + frac * dt); base += kd; k += 1
    return np.array(out)


def lif_encode(b, Rr, Cc, delta):
    a = np.exp(-dt / (Rr * Cc)); gg = Rr * (1 - a)
    y = 0.0; out = []
    drive = (uu[:-1] + uu[1:]) / 2 + b
    for i in range(len(drive)):
        yn = y * a + gg * drive[i]
        if yn >= delta:
            out.append(tt[i] + dt * (delta - y) / (yn - y)); yn = 0.0
        y = yn
    return np.array(out)


def asdm_encode(b, kd):
    out = []; z = 1.0; acc = 0.0
    inc = ((uu[:-1] + uu[1:]) / 2) * dt
    for i in range(len(inc)):
        step = z * inc[i] + b * dt
        if acc + step >= 2 * kd:
            fr = (2 * kd - acc) / step; out.append(tt[i] + dt * fr); z = -z; acc = (1 - fr) * (z * inc[i] + b * dt)
        else:
            acc += step
    return np.array(out)


xs = np.linspace(0, 1, 201)


def Gw(tk_, s_, w):
    a_, b_ = tk_[:-1], tk_[1:]
    x = a_[:, None] + (b_ - a_)[:, None] * xs[None, :]
    W = w(x, a_[:, None], b_[:, None])
    vals = W[:, None, :] * g(x[:, None, :] - s_[None, :, None])
    h = (b_ - a_) / (len(xs) - 1)
    return (vals[..., 0] + vals[..., -1] + 4 * vals[..., 1:-1:2].sum(-1) + 2 * vals[..., 2:-1:2].sum(-1)) * h[:, None] / 3


def dmat(n, sign=-1.0):
    """(n-1) x n matrix with rows [.. sign, 1 ..]: row k gives sign*x_k + x_{k+1}."""
    D = np.zeros((n - 1, n)); i = np.arange(n - 1)
    D[i, i] = sign; D[i, i + 1] = 1.0
    return D


pinv = lambda A: np.linalg.pinv(A, rcond=1e-10)

# =====================================================================================
# R. threshold-insensitive decoding (book §6.6)
# =====================================================================================
b, c = 1.0, C_BOUND
kd = 0.8 * (b - c) * TN
tk = iaf_encode(b, lambda k: kd)
gaps = np.diff(tk); s = (tk[1:] + tk[:-1]) / 2
G = Gint(tk[:-1, None], tk[1:, None], s[None, :])
I_true = np.interp(tk[1:], tt, Ucum) - np.interp(tk[:-1], tt, Ucum)
lhs = I_true[1:] - I_true[:-1]; rhs = -b * (gaps[1:] - gaps[:-1])
check("R1", "compensation principle (Lemma 18): int_{t_l+1}^{t_l+2} u - int_{t_l}^{t_l+1} u = -b[(t_l+2 - t_l+1) - (t_l+1 - t_l)], no delta",
      np.max(np.abs(lhs - rhs)) < 1e-9, f"{len(lhs)} pairs, max deviation {np.max(np.abs(lhs - rhs)):.1e}")
e_true = interior_err(te, synth(pinv(G) @ (kd - b * gaps), s))
mis = np.linspace(-0.2, 0.2, 21)
e_mis = [interior_err(te, synth(pinv(G) @ (kd * (1 + m_) - b * gaps), s)) for m_ in mis]
e10 = interior_err(te, synth(pinv(G) @ (1.1 * kd - b * gaps), s))
check("R2", "ordinary IAF decoder needs kappa*delta: told a value 10% too high, it fails",
      e10 > 30 * e_true, f"correct kappa*delta: error {e_true:.1e}; 10% too high: {e10:.2f}")
n = len(gaps)
B = -np.eye(n) + np.eye(n, k=1)                     # Lemma 19's square B
c_book = np.linalg.inv(B) @ np.linalg.pinv(B @ G @ np.linalg.inv(B), rcond=1e-10) @ B @ (1.1 * kd - b * gaps)
c_plain = pinv(G) @ (1.1 * kd - b * gaps)
e_book = interior_err(te, synth(c_book, s))
check("R3", "Lemma 19 as printed (square, invertible B) is the ordinary decoder: still needs delta",
      e_book > 30 * e_true and np.allclose(synth(c_book, s), synth(c_plain, s), atol=1e-6 * np.abs(synth(c_plain, s)).max()),
      f"with kappa*delta 10% too high: error {e_book:.2f}, same as the ordinary decoder")
D = dmat(n, -1.0)
Dq = -b * (gaps[1:] - gaps[:-1])                     # [Dq]_k = q_{k+1} - q_k, computed without delta
c_ins = np.linalg.pinv(D @ G, rcond=1e-10) @ Dq
u_ins = synth(c_ins, s)


def iaf_encode_cum(Ucum_, b_, kd_):
    acc = Ucum_ + b_ * (tt - T0); out = []; base = 0.0
    while True:
        j = np.searchsorted(acc, base + kd_, side="left")
        if j >= len(acc): break
        out.append(tt[j - 1] + (base + kd_ - acc[j - 1]) / (acc[j] - acc[j - 1]) * dt); base += kd_
    return np.array(out)


eps_ = 0.1
tk_alt = iaf_encode_cum((1 + eps_) * Ucum + eps_ * b * (tt - T0), b, (1 + eps_) * kd)
nn = min(len(tk_alt), len(tk))
check("R4", "the ambiguity: stimulus (1+eps)u + eps*b with threshold (1+eps)*kappa*delta fires exactly the same spikes as u with kappa*delta",
      len(tk_alt) == len(tk) and np.max(np.abs(tk_alt[:nn] - tk[:nn])) < 1e-8,
      f"eps = {eps_}: {len(tk)} spikes, max difference {np.max(np.abs(tk_alt[:nn] - tk[:nn])):.1e} s")


def family_fit(u_hat):
    """Fit u_hat = a*u + d on the interior; return a, d and the relative residual."""
    m = (te > 0.3) & (te < 0.9)
    X = np.c_[u(te[m]), np.ones(m.sum())]
    (a_, d_), *_ = np.linalg.lstsq(X, u_hat[m], rcond=None)
    res = np.linalg.norm(u_hat[m] - X @ [a_, d_]) / np.linalg.norm(u_hat[m])
    return a_, d_, res


a1, d1, r1 = family_fit(u_ins)
e_ins = interior_err(te, u_ins)
check("R5", "so the difference-only IAF decoder returns some member (1+eps)u + eps*b of that family, not u: delta is gone but so is the scale",
      r1 < 1e-3 and abs(d1 - (a1 - 1) * b) < 1e-2 * max(1.0, abs(a1 - 1)),
      f"fit a = {a1:.3f}, offset {d1:.3f} against (a-1)b = {(a1-1)*b:.3f}; residual {r1:.1e}; error against u {e_ins:.2f}")

Rr, Cc, d_l = 40.0, 0.01, 0.8
tl = lif_encode(b, Rr, Cc, d_l); gl = np.diff(tl); sl = (tl[1:] + tl[:-1]) / 2
Gl = Gw(tl, sl, lambda x, a_, b_: np.exp(-(b_ - x) / (Rr * Cc)))
Dql = Rr * Cc * b * (np.exp(-gl[1:] / (Rr * Cc)) - np.exp(-gl[:-1] / (Rr * Cc)))   # q_{k+1} - q_k
u_lins = synth(np.linalg.pinv(dmat(len(gl)) @ Gl, rcond=1e-10) @ Dql, sl)
a2, d2, r2 = family_fit(u_lins)
check("R6", "LIF: the same ambiguity, and the same family is returned (book §6.6.2's differences remove delta and the scale)",
      r2 < 1e-3 and abs(d2 - (a2 - 1) * b) < 1e-2 * max(1.0, abs(a2 - 1)),
      f"fit a = {a2:.3f}, offset {d2:.3f} against (a-1)b = {(a2-1)*b:.3f}; residual {r2:.1e}")
R["R"] = dict(te=te, u=u(te), u_wrong=synth(c_plain, s), u_ins=u_ins, a1=a1, d1=d1, mis=mis, e_mis=e_mis, e10=e10)

kd_a = 0.4 * (b - c) * TN
ta = asdm_encode(b, kd_a); ga = np.diff(ta); sa = (ta[1:] + ta[:-1]) / 2
sgn = (-1.0) ** (np.arange(len(ga)) + 1)
Ga = Gint(ta[:-1, None], ta[1:, None], sa[None, :])
Sa = dmat(len(ga), +1.0)                              # rows give x_k + x_{k+1}
Sq = sgn[:-1] * b * (ga[1:] - ga[:-1])               # q_{k+1} + q_k = (-1)^k b[(t_k+2 - t_k+1) - (t_k+1 - t_k)]
qa_true = sgn * (2 * kd_a - b * ga)
check("R7a", "ASDM: q_{k+1} + q_k does not contain delta (book §6.6.3)", np.max(np.abs(Sa @ qa_true - Sq)) < 1e-12)
e_ains = interior_err(te, synth(np.linalg.pinv(Sa @ Ga, rcond=1e-10) @ Sq, sa))
e_awrong = interior_err(te, synth(pinv(Ga) @ (sgn * (2.2 * kd_a - b * ga)), sa))
check("R7b", "ASDM: no ambiguity (its feedback is a +-b square wave, which cannot be rescaled), so the delta-insensitive decoder is exact", e_ains < 1e-3 and e_awrong > 10 * e_ains,
      f"insensitive: {e_ains:.1e}; ordinary with delta 10% too high: {e_awrong:.2f}")

rj = np.random.default_rng(3)
jit = 1 + 0.05 * rj.standard_normal(10000)


def asdm_encode_jit(b_, kd_, jit_):
    out = []; z = 1.0; acc = 0.0; k = 0
    inc = ((uu[:-1] + uu[1:]) / 2) * dt
    for i in range(len(inc)):
        step = z * inc[i] + b_ * dt
        thr = 2 * kd_ * jit_[k]
        if acc + step >= thr:
            fr = (thr - acc) / step; out.append(tt[i] + dt * fr); z = -z; acc = (1 - fr) * (z * inc[i] + b_ * dt); k += 1
        else:
            acc += step
    return np.array(out)


taj = asdm_encode_jit(b, kd_a, jit); gaj = np.diff(taj); saj = (taj[1:] + taj[:-1]) / 2
sgj = (-1.0) ** (np.arange(len(gaj)) + 1)
Gaj = Gint(taj[:-1, None], taj[1:, None], saj[None, :])
e_jit = interior_err(te, synth(np.linalg.pinv(dmat(len(gaj), +1.0) @ Gaj, rcond=1e-10) @ (sgj[:-1] * b * (gaj[1:] - gaj[:-1])), saj))
check("R8", "condition violated: a threshold that jitters from spike to spike (sd 5%) does not cancel in the sums",
      e_jit > 100 * e_ains, f"ASDM error {e_jit:.2f} (constant unknown threshold: {e_ains:.1e})")
R["R"].update(u_ains=synth(np.linalg.pinv(Sa @ Ga, rcond=1e-10) @ Sq, sa), e_ains=e_ains, e_jit=e_jit, a2=a2, d2=d2)

# =====================================================================================
# L. Lebesgue amplitude sampler: level crossings give samples u(t_k) = q_l
# =====================================================================================
def level_crossings(levels):
    tc, vc = [], []
    for q in levels:
        d = uu - q
        idx = np.where(d[:-1] * d[1:] < 0)[0]
        fr = d[idx] / (d[idx] - d[idx + 1])
        tc += list(tt[idx] + fr * dt); vc += [q] * len(idx)
    o = np.argsort(tc)
    return np.array(tc)[o], np.array(vc)[o]


def ias_decode(ts, vs):
    """Irregular samples u(t_k): u = sum_k c_k g(t - t_k), [G]_jk = g(t_j - t_k)."""
    Gs = g(ts[:, None] - ts[None, :])
    c_ = np.linalg.pinv(Gs, rcond=1e-9) @ vs
    return (c_[None, :] * g(te[:, None] - ts[None, :])).sum(1)


lv15 = np.linspace(-C_BOUND, C_BOUND, 15)
t15, v15 = level_crossings(lv15)
m15 = (t15 > 0.2) & (t15 < 1.0)
gap15 = np.diff(t15[m15]).max()
e15 = interior_err(te, ias_decode(t15, v15))
check("L1", "Lebesgue sampler, 15 levels: every gap between crossings below pi/Omega; recovery from the level values at the crossing times",
      gap15 < TN and e15 < 1e-2, f"{len(t15)} crossings, largest gap {gap15*1e3:.1f} ms against pi/Omega = {TN*1e3:.1f} ms; error {e15:.1e}")
sweep = []
for NL in (3, 4, 5, 7, 9, 15):
    t_, v_ = level_crossings(np.linspace(-C_BOUND, C_BOUND, NL))
    mm = (t_ > 0.2) & (t_ < 1.0)
    gmax = np.diff(np.concatenate(([0.2], t_[mm], [1.0]))).max()
    sweep.append((NL, len(t_), gmax, interior_err(te, ias_decode(t_, v_))))
NLbad = [r_ for r_ in sweep if r_[3] > 0.1]
lv5 = np.linspace(-C_BOUND, C_BOUND, NLbad[-1][0] if NLbad else 3)
t5, v5 = level_crossings(lv5)
m5 = (t5 > 0.2) & (t5 < 1.0)
gap5 = np.diff(t5[m5]).max()
e5 = interior_err(te, ias_decode(t5, v5))
check("L2", "too few levels: the crossings become too sparse and recovery fails (the gap condition is sufficient, not necessary)",
      bool(NLbad) and e5 > 0.1, " ; ".join(f"{a_} levels: {n_} crossings, largest gap {g_*1e3:.0f} ms, error {e_:.1e}" for a_, n_, g_, e_ in sweep))
s15 = (t15[1:] + t15[:-1]) / 2
G9 = Gint(t15[None, :-1], t15[None, 1:], s15[:, None])
c9 = np.linalg.pinv(G9, rcond=1e-10) @ u(s15)
e9 = interior_err(te, (c9[None, :] * Gint(t15[None, :-1], t15[None, 1:], te[:, None])).sum(1))
check("L3", "book Theorem 9 / the textbook notebook: crossing times as triggers, samples taken at their midpoints s_k (values a level-crossing device does not report)",
      e9 < 1e-2, f"error {e9:.1e}")
R["L"] = dict(sweep=sweep, tt=tt[::50], uu=uu[::50], te=te, u=u(te), t15=t15, v15=v15, lv15=lv15, u15=ias_decode(t15, v15),
              t5=t5, v5=v5, lv5=lv5, u5=ias_decode(t5, v5), e15=e15, e5=e5, gap15=gap15, gap5=gap5, TN=TN)

# =====================================================================================
# N, H. Hodgkin-Huxley (book constants, rest at 0 mV; ms, mV, uA/cm^2): iPRC families
# =====================================================================================
DTH = 0.01


def iprc_winfree(I, dphase=0.1, eps=0.05):
    """iPRC by Winfree's method, all phases integrated together: kick V by eps at phase theta,
    record the change in the next spike time (upward crossing of 40 mV). Returns theta, phi, period."""
    y0, _ = hh_cycle_start(I, DTH)
    th = np.arange(dphase, 40.0, dphase)
    Y = np.repeat(y0[:, None], len(th) + 1, axis=1)        # last column unperturbed
    kick_at = np.concatenate([np.round(th / DTH).astype(int), [-1]])
    done = np.full(Y.shape[1], np.nan)
    tcur = 0.0
    for nstep in range(int(60 / DTH)):
        hit = kick_at == nstep
        if hit.any(): Y[0, hit] += eps
        Yn = hh_step(Y, I, DTH)
        cr = (Y[0] < 40.0) & (Yn[0] >= 40.0) & np.isnan(done) & (tcur > 1.0)
        if cr.any():
            done[cr] = tcur + (40.0 - Y[0, cr]) / (Yn[0, cr] - Y[0, cr]) * DTH
        Y, tcur = Yn, tcur + DTH
        if not np.isnan(done[-1]) and np.all(~np.isnan(done[:-1][th < done[-1]])):
            break
    P = done[-1]
    keep = th < P - dphase / 2
    phi = (P - done[:-1][keep]) / eps
    return np.concatenate(([0.0], th[keep], [P])), np.concatenate(([0.0], phi, [0.0])), P


fam = {}
for I in [7.0, 10.0, 20.0, 40.0, 70.0]:
    fam[I] = iprc_winfree(I)
P70 = fam[70.0][2]
periods = [fam[I][2] for I in sorted(fam)]
check("N1", "the period falls as the bias current rises, and the iPRC changes shape with it (iPRC family, book Figs 4.16-4.17)",
      all(np.diff(periods) < 0), " ; ".join(f"I = {I:g}: period {fam[I][2]:.2f} ms, iPRC range [{fam[I][1].min():.3f}, {fam[I][1].max():.3f}] ms/mV" for I in sorted(fam)))
grid = np.round(np.arange(7.5, 13.01, 0.25), 3)
gfam = {I: iprc_winfree(I) for I in grid}
Pg = np.array([gfam[I][2] for I in grid])
dPdI = np.gradient(Pg, grid)
int_phi = np.array([np.trapz(gfam[I][1], gfam[I][0]) for I in grid])
i10 = int(np.argmin(np.abs(grid - 10.0)))
check("N2", "dT/dI = -int_0^T phi(t; I) dt: a constant extra current eps over one cycle advances the spike by eps * int phi",
      abs(dPdI[i10] + int_phi[i10]) < 0.1 * abs(dPdI[i10]),
      f"at I = 10: dT/dI = {dPdI[i10]:.3f} ms per uA/cm^2, -int phi = {-int_phi[i10]:.3f}")
R["N"] = dict(fam=fam, grid=grid, Pg=Pg, dPdI=dPdI, int_phi=int_phi)

# ---- the encoding experiment of guide 2, card L6.5: I = 10, 12 Hz stimulus added to dV/dt
I_B = 10.0
OmH = 2 * np.pi * 0.012                                   # rad/ms
TNH = np.pi / OmH
gH = lambda t: OmH / np.pi * np.sinc(OmH * t / np.pi)
nodesH = np.arange(60.0, 340.0 + 1e-9, TNH)
cH = np.random.default_rng(5).uniform(-1, 1, len(nodesH))
uH_raw = lambda t: (cH[None, :] * np.sinc((np.atleast_1d(t)[:, None] - nodesH[None, :]) / TNH)).sum(1)
tgH = np.arange(0, 400 + DTH / 2, DTH)
uH_shape = uH_raw(tgH); uH_shape /= np.abs(uH_shape).max()
y0_10, P10_ = hh_cycle_start(I_B, DTH)
th10, phi10, P10 = gfam[10.0] if 10.0 in gfam else iprc_winfree(10.0)


def encode_hh(A):
    y = y0_10.copy(); sp_ = [0.0]
    ug = A * uH_shape
    for n_ in range(len(tgH) - 1):
        yn = hh_step(y, I_B, DTH, ug[n_], ug[n_ + 1])
        if y[0] < 40.0 <= yn[0] and tgH[n_] > sp_[-1] + 1.0:
            sp_.append(tgH[n_] + (40.0 - y[0]) / (yn[0] - y[0]) * DTH)
        y = yn
    return np.array(sp_)


phase_grid = np.linspace(0, 1, 400)
fam_norm = np.array([np.interp(phase_grid * gfam[I][2], gfam[I][0], gfam[I][1]) for I in grid])   # iPRC vs normalized phase


def iprc_at(I):
    """iPRC at any current in the grid's range: interpolate in I at fixed normalized phase."""
    j = np.clip(np.searchsorted(grid, I) - 1, 0, len(grid) - 2)
    w = (I - grid[j]) / (grid[j + 1] - grid[j])
    row = (1 - w) * fam_norm[j] + w * fam_norm[j + 1]
    P = (1 - w) * Pg[j] + w * Pg[j + 1]
    return (lambda t: np.interp(t / P, phase_grid, row, right=0.0)), P


Ifrom = lambda T: np.interp(T, Pg[::-1], grid[::-1])     # invert the period curve (period falls with I)
teH = np.linspace(0, 400, 4001)
mH = (teH > 80) & (teH < 320)
xsH = np.linspace(0, 1, 101)


def G_weighted(tk_, wfun):
    """[G]_lk = int_{t_l}^{t_l+1} w_l(x - t_l) g(x - s_k) dx (Simpson)."""
    s_ = (tk_[1:] + tk_[:-1]) / 2
    a_, b_ = tk_[:-1], tk_[1:]
    x = a_[:, None] + (b_ - a_)[:, None] * xsH[None, :]
    W = np.array([wfun(l)(x[l] - a_[l]) for l in range(len(a_))])
    vals = W[:, None, :] * gH(x[:, None, :] - s_[None, :, None])
    h = (b_ - a_) / (len(xsH) - 1)
    return (vals[..., 0] + vals[..., -1] + 4 * vals[..., 1:-1:2].sum(-1) + 2 * vals[..., 2:-1:2].sum(-1)) * h[:, None] / 3, s_


def decode_hh(tk_, mode):
    d_ = np.diff(tk_)
    if mode == "fixed":                                   # one iPRC, at the bias current (guide 2's decoder)
        f10 = lambda t: np.interp(t, th10, phi10, right=0.0)
        G_, s_ = G_weighted(tk_, lambda l: f10)
        q_ = P10 - d_
    else:                                                 # conditional: operating point from each interval
        Ihat = Ifrom(d_)
        prcs = [iprc_at(I)[0] for I in Ihat]
        G_, s_ = G_weighted(tk_, lambda l: prcs[l])
        q_ = np.array([(Ihat[l] - I_B) * np.trapz(prcs[l](np.linspace(0, d_[l], 400)), np.linspace(0, d_[l], 400)) for l in range(len(d_))])
    c_ = np.linalg.pinv(G_, rcond=1e-6) @ q_
    uh = (c_[None, :] * gH(teH[:, None] - s_[None, :])).sum(1)
    true = A_cur * np.interp(teH, tgH, uH_shape)
    return uh, np.sqrt(np.mean((uh - true)[mH] ** 2) / np.mean(true[mH] ** 2))


R["H"] = dict(teH=teH, rows=[])
for A_cur in (0.4, 1.0, 2.0):
    tkH = encode_hh(A_cur)
    uf, ef = decode_hh(tkH, "fixed")
    ucd, ec = decode_hh(tkH, "cond")
    R["H"]["rows"].append((A_cur, len(tkH), ef, ec))
    R["H"][A_cur] = dict(tk=tkH, uf=uf, uc=ucd, true=A_cur * np.interp(teH, tgH, uH_shape),
                         Ihat=Ifrom(np.diff(tkH)), mid=(tkH[1:] + tkH[:-1]) / 2,
                         Itrue=np.array([I_B + A_cur * np.mean(uH_shape[(tgH >= a_) & (tgH < b_)]) for a_, b_ in zip(tkH[:-1], tkH[1:])]))
rows = R["H"]["rows"]
check("H1", "guide 2's experiment re-simulated (new random 12 Hz stimulus, A = 0.4 mV/ms) and decoded with one iPRC: a few percent error, as in the card (12% there)",
      0.01 < rows[0][2] < 0.25, f"{rows[0][1]} spikes, error {rows[0][2]:.0%}")
check("H2", "conditional iPRCs (operating point read from each interval, iPRC taken from the family) reduce the error as the stimulus grows",
      rows[-1][3] < rows[-1][2] and rows[1][3] < rows[1][2],
      " ; ".join(f"A = {r_[0]}: one iPRC {r_[2]:.0%}, conditional {r_[3]:.0%}" for r_ in rows))
dI = R["H"][2.0]["Ihat"] - R["H"][2.0]["Itrue"]
check("H3", "the operating point read off each interval tracks the true mean current on that interval",
      np.sqrt(np.mean(dI ** 2)) < 0.25 * np.std(R["H"][2.0]["Itrue"]) + 0.05,
      f"A = 2: RMS difference {np.sqrt(np.mean(dI**2)):.2f} uA/cm^2 against a spread of {np.std(R['H'][2.0]['Itrue']):.2f}")

# PIF timing error against input amplitude (textbook ch. 4 appendix)
amps = [0.25, 0.5, 1.0, 2.0, 3.0]
pif_err = []
f10 = lambda t: np.interp(t, th10, phi10, right=0.0)
for A_ in amps:
    tk_ = encode_hh(A_)
    pred = []
    for a_, b_ in zip(tk_[:-1], tk_[1:]):
        xg_ = np.arange(a_, a_ + 1.5 * P10, 0.001)
        integrand = 1 + f10(xg_ - a_) * A_ * np.interp(xg_, tgH, uH_shape)
        acc = np.concatenate(([0.0], np.cumsum((integrand[1:] + integrand[:-1]) / 2 * 0.001)))
        j = np.searchsorted(acc, P10)
        pred.append(xg_[j - 1] + (P10 - acc[j - 1]) / (acc[j] - acc[j - 1]) * 0.001)
    pred = np.array(pred); act = tk_[1:]
    m_ = (act > 80) & (act < 320)
    pif_err.append((A_, np.mean(np.abs(pred - act)[m_]), np.mean(np.abs(np.diff(tk_)[m_] - P10))))
R["N"]["pif_err"] = pif_err
ratio = [e_ / s_ for _, e_, s_ in pif_err]
check("N3", "the PIF model's spike-time error grows faster than the shift it predicts (textbook ch. 4 appendix)",
      ratio[-1] > 2 * ratio[0], " ; ".join(f"A = {a_}: error {e_:.3f} ms of a {s_:.2f} ms shift" for a_, e_, s_ in pif_err))

with open(os.path.join(OUT, "additions_results.pkl"), "wb") as f:
    pickle.dump(R, f)
print(f"\nADDITIONS: {sum(results)}/{len(results)} checks passed")
