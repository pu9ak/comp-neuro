"""Checks for guide 5 (Lectures 12-13; book ch. 13-15) and the final-exam practice sheet.

Every circuit is simulated on a time grid (integrate-and-fire neurons by the trapezoid rule with
interpolated threshold crossings; Hodgkin-Huxley by RK4). Identification uses only the stimuli, the
known circuit parameters and the spike times; the hidden filter is used only to score the result.
Run:  python3 verify_g5.py        (NumPy, SciPy, SymPy; about a minute)
"""
import os, pickle, math
import numpy as np
import sympy as sp
from scipy.signal import fftconvolve
from g5_common import Trig, TAU, random_coeffs, flipped_space, iaf_run, hh_cycle_start, hh_step, hh_next_spike, gabor_drift, centre_surround, dendritic_filter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_out")
os.makedirs(OUT, exist_ok=True)
R = {}          # results kept for the figures
results = []


def check(cid, claim, ok, note=""):
    results.append(bool(ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {cid}: {claim}" + (f"  -> {note}" if note else ""))


def rel(a, b):
    return float(np.linalg.norm(a - b) / np.linalg.norm(b))


def rank(A, tol=1e-8):
    s = np.linalg.svd(A, compute_uv=False)
    return int((s > tol * s[0]).sum())


def db(x):
    return 20 * np.log10(x)


# =====================================================================================
# A. Symbolic checks: the multidimensional measurement functional (book eqs 13.9, 13.13, 13.20)
# =====================================================================================
x, s, t, a, b = sp.symbols("x s t a b", real=True)
Lx, Om, RCs = sp.Integer(2), sp.Symbol("Omega", positive=True), sp.Symbol("RC", positive=True)
Tx = 2 * sp.pi * Lx / Om
ex = lambda l, z: sp.exp(sp.I * l * Om * z / Lx) / sp.sqrt(Tx)
ok = all(sp.simplify(sp.integrate(ex(l, x) * ex(m, x), (x, 0, Tx)) - (1 if m == -l else 0)) == 0
         for l in range(-2, 3) for m in range(-2, 3))
check("A1", "spatial integral without conjugate: int_0^T e_l1(x) e_m1(x) dx = 1 if m1 = -l1, else 0 (SymPy)", ok,
      "this is the sign reversal u_{-l1,...,-l(n-1), ln}")
ok = all(sp.simplify(sp.integrate(ex(l, t - s) * ex(m, s), (s, 0, Tx)) - (sp.sqrt(Tx) * ex(l, t) if m == l else 0)) == 0
         for l in range(-2, 3) for m in range(-2, 3))
check("A2", "temporal convolution: int_0^T e_l(t - s) e_m(s) ds = sqrt(T) e_l(t) if m = l, else 0 (SymPy)", ok,
      "time keeps its sign: convolution, not correlation")
l = sp.Integer(3)
lhs = sp.sqrt(Tx) * sp.integrate(ex(l, t) * sp.exp((t - b) / RCs), (t, a, b))
rhs = RCs * Lx * sp.sqrt(Tx) / (sp.I * l * Om * RCs + Lx) * (ex(l, b) - ex(l, a) * sp.exp((a - b) / RCs))
check("A3", "leaky-IAF entry: sqrt(T) int_tk^tk+1 e_l(t) exp((t - tk+1)/RC) dt = RC L sqrt(T)/(j l Om RC + L) [e_l(tk+1) - e_l(tk) exp((tk - tk+1)/RC)] (SymPy)",
      sp.simplify(sp.expand(lhs - rhs)) == 0, "L12 slide 31, book eq 13.17")
lim = sp.limit(rhs, RCs, sp.oo)
ideal = Lx * sp.sqrt(Tx) * (ex(l, b) - ex(l, a)) / (sp.I * l * Om)
check("A4", "R -> infinity gives the ideal-IAF entry L sqrt(T)(e_l(tk+1) - e_l(tk))/(j l Om) (SymPy, book Remark 60)",
      sp.simplify(lim - ideal) == 0)

# =====================================================================================
# B. A spatiotemporal [Filter]-[LIF] circuit, n = 2 (space x, time t)
# =====================================================================================
sx, st = Trig(2, TAU * 2.0), Trig(3, TAU * 20.0)          # T1 = 1 (space), T2 = 0.15 s (time)
D = len(sx.ls) * len(st.ls)                                # 5 x 7 = 35 unknowns
S = 0.1                                                    # temporal support of the filter (s)
dt = 2e-5
xg = np.linspace(0, sx.T, 101)
sg_ = np.arange(0, S + dt / 2, dt)


def proj2(hfun):
    """Projection coefficients h_{l1 l2} = <h, e_l1 e_l2> by quadrature on [0, T1] x [0, S]."""
    X, Tt = np.meshgrid(xg, sg_, indexing="ij")
    H = hfun(X, Tt)
    A = np.trapz(H[:, :, None] * np.conj(st.E(sg_))[None, :, :], sg_, axis=1)   # x by l2
    return np.trapz(np.conj(sx.E(xg))[:, :, None] * A[:, None, :], xg, axis=0)  # l1 by l2


def v_direct(hfun, c, tgrid):
    """v(t) = int_0^T1 int_0^S h(x, s) u(x, t - s) ds dx, by direct numerical convolution on tgrid's step."""
    dtl = tgrid[1] - tgrid[0]
    sgl = np.arange(0, S + dtl / 2, dtl)
    tu = np.arange(tgrid[0] - sgl[-1], tgrid[-1] + dtl / 2, dtl)
    U = np.real(sx.E(xg) @ c @ st.E(tu).T)                 # u(x, t) on the grid
    X, Tt = np.meshgrid(xg, sgl, indexing="ij")
    H = hfun(X, Tt)
    rows = np.array([fftconvolve(H[i], U[i], mode="valid") * dtl for i in range(len(xg))])
    v = np.trapz(rows, xg, axis=0)
    return v[: len(tgrid)]


def lif_rows(c, tk, RC, flip=True):
    """Rows of Phi for one trial: [Phi]_{k,(l1,l2)} = sqrt(T2) u_{-l1,l2} int e_l2(t) exp((t - tk+1)/RC) dt."""
    cc = flipped_space(c) if flip else c
    I = st.int_e_lif(tk[:-1], tk[1:], RC)                  # intervals by l2
    return np.sqrt(st.T) * (I[:, None, :] * cc[None, :, :]).reshape(len(tk) - 1, D)


rng = np.random.default_rng(5)
htrue = proj2(gabor_drift).reshape(D)
lifp = dict(b=1.0, kappa=1.0, delta=0.004, sign=1, RC=0.05)
tg = np.arange(0, st.T + dt / 2, dt)
trials = []
for i in range(12):
    c = random_coeffs(rng, (len(sx.ls), len(st.ls)))
    v = v_direct(gabor_drift, c, tg)
    scale = 0.4 / np.max(np.abs(v))
    c, v = c * scale, v * scale
    (sp_,) = iaf_run(tg, [v], [lifp])
    tk = np.concatenate(([0.0], sp_))                       # the integrator starts from 0 at t = 0
    q = lifp["kappa"] * lifp["delta"] + lifp["b"] * lifp["RC"] * (np.exp(-np.diff(tk) / lifp["RC"]) - 1)
    trials.append(dict(c=c, v=v, tk=tk, q=q))
R["B"] = dict(tg=tg, v0=trials[0]["v"], tk0=trials[0]["tk"], htrue=htrue, sx=(sx.L, sx.Om), st=(st.L, st.Om))


def identify(trs, flip=True, nspk=None):
    P, q = [], []
    for tr in trs:
        tk = tr["tk"] if nspk is None else tr["tk"][1:nspk + 1]
        qq = tr["q"] if nspk is None else tr["q"][1:nspk]
        P.append(lif_rows(tr["c"], tk, lifp["RC"], flip)); q.append(qq)
    P, q = np.vstack(P), np.concatenate(q)
    return np.linalg.pinv(P, rcond=1e-9) @ q, P


N5 = 2 * sx.L + 1
hN, P = identify(trials[:N5])
e1 = rel(hN, htrue)
spk = [len(tr["tk"]) - 1 for tr in trials[:N5]]
check("B1", "SISO spatiotemporal CIM (Theorem 29): N = 2L1 + 1 = 5 trials, >= 2L2 + 2 = 8 spikes each, identify Ph",
      e1 < 1e-3, f"{D} unknowns, {sum(spk)} spikes ({min(spk)}-{max(spk)} per trial), rank {rank(P)}; error vs Ph {e1:.1e}")
R["B"]["hN"] = hN
hbad, _ = identify(trials[:N5], flip=False)
e2 = rel(hbad, htrue)
check("B2", "sign reversal dropped (u_{l1,l2} in place of u_{-l1,l2}): identification fails", e2 > 0.3, f"error {e2:.2f}")
R["B"]["hbad"] = hbad
h4, P4 = identify(trials[: N5 - 1])
check("B3", "N = 4 < 2L1 + 1 trials, spikes plentiful: rank stays N(2L2 + 1) and Ph is not identified",
      rank(P4) == (N5 - 1) * len(st.ls) and rel(h4, htrue) > 0.1, f"rank {rank(P4)} of {D}; error {rel(h4, htrue):.2f}")
P1 = lif_rows(trials[0]["c"], trials[0]["tk"], lifp["RC"])
check("B4", "one trial gives at most 2L2 + 1 informative measurements however many spikes",
      rank(P1) == len(st.ls), f"{P1.shape[0]} measurements, rank {rank(P1)} = 2L2 + 1 = {len(st.ls)}")
R["B"]["rank_vs_N"] = [(n, rank(identify(trials[:n])[1])) for n in range(1, 9)]
R["B"]["rank_vs_spikes"] = [(k, rank(lif_rows(trials[0]["c"], trials[0]["tk"][: k + 1], lifp["RC"]))) for k in range(1, 16)]
# slide 35: nu < 2Lt + 2 spikes per trial
nu = 4
Nprod, Nsum = math.ceil(D / (nu - 1)), math.ceil((len(sx.ls) + len(st.ls)) / (nu - 1))
hp, Pp = identify(trials[:Nprod], nspk=nu)
hs, Ps_ = identify(trials[:Nsum], nspk=nu)
check("B5", f"few spikes per trial (nu = {nu}): N = ceil(prod(2Lp+1)/(nu - 1)) = {Nprod} trials identify Ph; the sum written on L12 slide 35 gives {Nsum}, too few",
      rel(hp, htrue) < 1e-3 and rank(Ps_) < D, f"product: rank {rank(Pp)}, error {rel(hp, htrue):.1e}; sum: rank {rank(Ps_)} of {D}")

# =====================================================================================
# C. Spatial CIM (Theorem 28): still images, ideal IAF
# =====================================================================================
sxx, syy = Trig(2, TAU * 2.0), Trig(2, TAU * 2.0)
xs = np.linspace(0, 1, 121)
Xs, Ys = np.meshgrid(xs, xs, indexing="ij")
hsp = 30 * np.exp(-((Xs - 0.5) ** 2 + (Ys - 0.5) ** 2) / (2 * 0.12 ** 2)) * np.cos(TAU * 1.5 * (0.8 * (Xs - 0.5) + 0.6 * (Ys - 0.5)))
Ex, Ey = sxx.E(xs), syy.E(xs)
htrue_sp = np.trapz(np.trapz(hsp[:, :, None, None] * np.conj(Ex)[:, None, :, None] * np.conj(Ey)[None, :, None, :], xs, axis=0), xs, axis=0).reshape(25)
iafp = dict(b=1.0, kappa=1.0, delta=0.02, sign=1)
tgs = np.arange(0, 0.12 + 1e-5, 1e-5)
rows, qs = [], []
for i in range(25):
    c = random_coeffs(rng, (5, 5))
    U = np.real(Ex @ c @ Ey.T)
    c = c * 0.5 / np.max(np.abs(U)); U = np.real(Ex @ c @ Ey.T)
    vv = np.trapz(np.trapz(hsp * U, xs, axis=1), xs)
    vv = vv * 0.5 / max(abs(vv), 0.5)                       # keep |v| < b
    c = c * (vv / np.trapz(np.trapz(hsp * U, xs, axis=1), xs))
    (spk_,) = iaf_run(tgs, [np.full(len(tgs), vv)], [iafp])
    tk = np.concatenate(([0.0], spk_))
    dd = np.diff(tk)
    rows.append(np.flip(c).reshape(1, 25) * dd[:, None])   # u_{-l1,-l2} (t_{k+1} - t_k)
    qs.append(iafp["kappa"] * iafp["delta"] - iafp["b"] * dd)
Pa, qa = np.vstack(rows), np.concatenate(qs)
hsp_est = np.linalg.pinv(Pa, rcond=1e-10) @ qa
check("C1", "spatial CIM (Theorem 28): N = (2L1+1)(2L2+1) = 25 still images identify Ph2",
      rel(hsp_est, htrue_sp) < 1e-3, f"{Pa.shape[0]} intervals, rank {rank(Pa)}; error {rel(hsp_est, htrue_sp):.1e}")
P24 = np.vstack(rows[:24])
check("C2", "24 images: rank 24 < 25 even with several intervals per image (one interval per image is all an image gives)",
      rank(P24) == 24, f"{P24.shape[0]} intervals, rank {rank(P24)}")
R["C"] = dict(hsp=hsp, htrue_sp=htrue_sp, hsp_est=hsp_est)

# =====================================================================================
# D. MISO spatiotemporal circuit into an ON-OFF pair with self and cross feedback (HW6 problem 1)
# =====================================================================================
alpha = lambda A, tau: (lambda z: A * (z / tau) * np.exp(1 - z / tau))
def alpha_int(A, tau, lo, hi):
    """int_lo^hi of A (z/tau) e^{1 - z/tau} dz for 0 <= lo <= hi."""
    F = lambda z: -A * math.e * tau * (1 + z / tau) * np.exp(-z / tau)
    return F(hi) - F(lo)
k11, k21, k22, k12 = (0.15, 0.003), (0.1, 0.004), (0.15, 0.003), (0.1, 0.004)
neur = [dict(b=1.0, kappa=1.0, delta=0.004, sign=+1), dict(b=-1.0, kappa=1.0, delta=0.004, sign=-1)]
fbs = {(0, 0): (alpha(*k11), +1), (1, 0): (alpha(*k21), +1), (1, 1): (alpha(*k22), -1), (0, 1): (alpha(*k12), -1)}
dtm = 4e-5
tgm = np.arange(0, 2 * st.T + dtm / 2, dtm)
h1c = proj2(gabor_drift).reshape(D)
h2c = proj2(centre_surround).reshape(D)
htrue_m = np.concatenate([h1c, h2c])                       # ordered [h^1 ; h^2] (book Theorem 25 order)


def v_direct_m(c1, c2, tgrid):
    return v_direct(gabor_drift, c1, tgrid) + v_direct(centre_surround, c2, tgrid)


def fb_sum(own, other, k_own, k_oth, a_, b_, kidx_start):
    """Feedback integrals over [a_, b_]: self over own spikes t_l <= a_, cross over other spikes t_l < b_."""
    s_self = sum(alpha_int(*k_own, a_ - tl, b_ - tl) for tl in own if tl <= a_ + 1e-12)
    s_cross = sum(alpha_int(*k_oth, max(a_, tl) - tl, b_ - tl) for tl in other if tl < b_)
    return s_self, s_cross


def miso_rows(c1, c2, tk):
    I = st.int_e(tk[:-1], tk[1:])
    blocks = [np.sqrt(st.T) * (I[:, None, :] * flipped_space(c)[None, :, :]).reshape(len(tk) - 1, D) for c in (c1, c2)]
    return np.hstack(blocks)


mtrials = []
for i in range(11):
    c1 = random_coeffs(rng, (5, 7)); c2 = random_coeffs(rng, (5, 7))
    v = v_direct_m(c1, c2, tgm)
    sc = 0.4 / np.max(np.abs(v)); c1, c2, v = c1 * sc, c2 * sc, v * sc
    s_on, s_off = iaf_run(tgm, [v, v], neur, fbs)
    rows_, q_, qnofb = [], [], []
    for j, (own, oth) in enumerate(((s_on, s_off), (s_off, s_on))):
        tk = np.concatenate(([0.0], own))
        rows_.append(miso_rows(c1, c2, tk))
        for a_, b_ in zip(tk[:-1], tk[1:]):
            if j == 0:
                ss, sc_ = fb_sum(own, oth, k11, k21, a_, b_, 0)
                base = neur[0]["kappa"] * neur[0]["delta"] - neur[0]["b"] * (b_ - a_)
                q_.append(base - ss - sc_); qnofb.append(base)
            else:
                ss, sc_ = fb_sum(own, oth, k22, k12, a_, b_, 0)
                base = -neur[1]["kappa"] * neur[1]["delta"] - neur[1]["b"] * (b_ - a_)
                q_.append(base + ss + sc_); qnofb.append(base)
    mtrials.append(dict(P=np.vstack(rows_), q=np.array(q_), q0=np.array(qnofb), n=(len(s_on), len(s_off)), v=v, s_on=s_on, s_off=s_off))
NM = 2 * (2 * sx.L + 1)
Pm = np.vstack([m["P"] for m in mtrials[:NM]]); qm = np.concatenate([m["q"] for m in mtrials[:NM]])
hm = np.linalg.pinv(Pm, rcond=1e-9) @ qm
em = rel(hm, htrue_m)
nsp = [sum(m["n"]) for m in mtrials[:NM]]
check("D1", "HW6 P1 circuit (2 inputs, ON-OFF pair, self + cross feedback known): N = M(2L1+1) = 10 trials identify Ph^1 and Ph^2 jointly",
      em < 1e-2, f"{2*D} unknowns, {sum(nsp)} spikes from both neurons, rank {rank(Pm)}; error {em:.1e} (h^1 {rel(hm[:D], h1c):.1e}, h^2 {rel(hm[D:], h2c):.1e})")
qm0 = np.concatenate([m["q0"] for m in mtrials[:NM]])
em0 = rel(np.linalg.pinv(Pm, rcond=1e-9) @ qm0, htrue_m)
check("D2", "feedback terms left out of q: identification fails", em0 > 0.1, f"error {em0:.2f}")
Pm9 = np.vstack([m["P"] for m in mtrials[: NM - 1]])
check("D3", "N = 9 < M(2L1+1) trials: rank at most 9(2L2+1) = 63 < 70", rank(Pm9) == 63, f"rank {rank(Pm9)}")
check("D4", "two neurons see the same v: one trial still gives rank 2L2 + 1 = 7, not more",
      rank(mtrials[0]["P"]) == 7, f"{mtrials[0]['P'].shape[0]} measurements from both neurons, rank {rank(mtrials[0]['P'])}")
R["D"] = dict(tg=tgm, v=mtrials[0]["v"], s_on=mtrials[0]["s_on"], s_off=mtrials[0]["s_off"], err=em, err0=em0,
              rank_vs_N=[(n, rank(np.vstack([m["P"] for m in mtrials[:n]]))) for n in range(1, 12)])

# =====================================================================================
# E. iPRC identification (L12 slides 49-54, book Theorem 30, eq 14.6)
# =====================================================================================
Ts, Oms, Ls = sp.symbols("T Omega L", positive=True)
m_, l_ = sp.symbols("m l", integer=True)
ee = lambda p, z: sp.exp(sp.I * p * Oms * z / Ls) / sp.sqrt(Ts)
tk_, tk1 = sp.symbols("t_k t_k1", real=True)
z = sp.Symbol("z", real=True)
lhs0 = sp.integrate(ee(m_, z) * ee(-m_, z), (z, tk_, tk1))           # the m = -l term: int u_m e_m e_l with l = -m
printed = (tk1 - tk_) / sp.sqrt(Ts)                                  # slide 52: (1/sqrt T) u_{-l} (t_{k+1} - t_k)
corrected = (tk1 - tk_) / Ts
check("E1", "iPRC matrix, term m = -l: int_tk^tk+1 e_{-l}(s) e_l(s) ds = (tk+1 - tk)/T (SymPy); L12 slide 52 and book eq 14.6 print (tk+1 - tk)/sqrt(T)",
      sp.simplify(lhs0 - corrected) == 0 and sp.simplify(lhs0 - printed) != 0, "the printed term is too large by sqrt(T)")

I_b, dth = 70.0, 0.01
y0, P0 = hh_cycle_start(I_b, dth)
orbit = [y0.copy()]
yy = y0.copy()
for _ in range(int(P0 / dth) + 2):
    yy = hh_step(yy, I_b, dth); orbit.append(yy.copy())
eps = 0.05
phases = np.arange(0.2, P0 - 0.2, 0.1)
def isi_from(y, t0):
    yv, tt = y.copy(), t0
    while tt < 40:
        yn = hh_step(yv, I_b, dth)
        if yv[0] < 40 <= yn[0]:
            return tt + (40 - yv[0]) / (yn[0] - yv[0]) * dth
        yv, tt = yn, tt + dth
P0num = isi_from(y0, 0.0)
prc = []
for th in phases:
    n0 = int(round(th / dth))
    yk = orbit[n0].copy(); yk[0] += eps
    prc.append((P0num - isi_from(yk, n0 * dth)) / eps)
phi = np.array(prc)                                                  # iPRC, ms per mV (Winfree)
ph_full = np.concatenate(([0.0], phases, [P0num]))
phi_full = np.concatenate(([0.0], phi, [0.0]))
R["E"] = dict(P0=P0num, phases=ph_full, phi=phi_full)


def iprc_experiment(L, Ntr, amp, seed, Tfac=1.1):
    sp1 = Trig(L, TAU * L / (Tfac * P0num))                          # T = 1.1 x period
    r = np.random.default_rng(seed)
    tq = np.linspace(0, sp1.T, 4001)
    psi_true = np.trapz(np.interp(tq, ph_full, phi_full, right=0.0)[:, None] * np.conj(sp1.E(tq)), tq, axis=0)
    rows_c, rows_p, rows_f, qv = [], [], [], []
    for i in range(Ntr):
        c = random_coeffs(r, (2 * L + 1,))
        uu = lambda tt, c=c: float(np.real(sp1.E([tt])[0] @ c))
        mx = np.max(np.abs(np.real(sp1.E(tq) @ c))); c = c * amp / mx
        isi = hh_next_spike(y0, I_b, dth, lambda tt, c=c: float(np.real(sp1.E([tt])[0] @ c)))
        qv.append(P0num - isi)
        # Phi entries, slide 52 closed form (with and without the sqrt(T) fix), and the full-period functional
        rc, rp = [], []
        for l in sp1.ls:
            acc = 0.0
            for mi, m in enumerate(sp1.ls):
                if m == -l: continue
                p = l + m
                acc += c[mi] * sp1.L * (np.exp(1j * p * sp1.Om * isi / sp1.L) - 1) / (1j * p * sp1.Om * np.sqrt(sp1.T))
            um = c[list(sp1.ls).index(-l)]
            rc.append((acc + um * isi / np.sqrt(sp1.T)) / np.sqrt(sp1.T))
            rp.append((acc + um * isi) / np.sqrt(sp1.T))
        rows_c.append(rc); rows_p.append(rp); rows_f.append(np.flip(c))
    qv = np.array(qv)
    sol = {k: np.linalg.pinv(np.array(v_), rcond=1e-10) @ qv for k, v_ in (("c", rows_c), ("p", rows_p), ("f", rows_f))}
    return sp1, psi_true, sol, np.array(rows_c)


sp4, psi4, sol4, rows4 = iprc_experiment(4, 30, 0.3, 11)
ec, ep, ef = rel(sol4["c"], psi4), rel(sol4["p"], psi4), rel(sol4["f"], psi4)
# direct quadrature of one corrected row
cq = random_coeffs(np.random.default_rng(3), (9,)); isi_q = 7.3
tq = np.linspace(0, isi_q, 20001)
row_q = np.trapz(np.real(sp4.E(tq) @ cq)[:, None] * sp4.E(tq), tq, axis=0)
acc_row = []
for l in sp4.ls:
    acc = sum(cq[mi] * sp4.L * (np.exp(1j * (l + m) * sp4.Om * isi_q / sp4.L) - 1) / (1j * (l + m) * sp4.Om * np.sqrt(sp4.T))
              for mi, m in enumerate(sp4.ls) if m != -l)
    acc_row.append((acc + cq[list(sp4.ls).index(-l)] * isi_q / np.sqrt(sp4.T)) / np.sqrt(sp4.T))
check("E2", "corrected eq 14.6 equals the quadrature int_tk^tk+1 u(s) e_l(s) ds", rel(np.array(acc_row), row_q) < 1e-6,
      f"relative difference {rel(np.array(acc_row), row_q):.1e}")
check("E3", f"HH neuron (I = {I_b:.0f} uA/cm^2, period {P0num:.3f} ms), 30 weak spike-triggered waveforms, L = 4: corrected eq 14.6 identifies P phi",
      ec < 0.1, f"error vs P phi {ec:.3f} (printed eq 14.6: {ep:.2f}; full-period functional Phi_kl = u_-l: {ef:.3f})")
check("E4", "printed eq 14.6 (sqrt(T) slip) does not identify P phi", ep > 3 * ec, f"error {ep:.2f}")
bw = []
for L in (1, 2, 3, 4, 6, 8):
    spL, psiL, solL, _ = iprc_experiment(L, 4 * L + 10, 0.3, 20 + L)
    tq2 = np.linspace(0, P0num, 2000)
    phiq = np.interp(tq2, ph_full, phi_full)
    est = np.real(spL.E(tq2) @ solL["c"]); proj = np.real(spL.E(tq2) @ psiL)
    bw.append((L, 1000 * spL.Om / TAU, db(np.linalg.norm(est - phiq) / np.linalg.norm(phiq)), db(np.linalg.norm(est - proj) / np.linalg.norm(proj)), est, proj))
R["E"]["bw"] = [(b_[0], b_[1], b_[2], b_[3]) for b_ in bw]
R["E"]["curves"] = {b_[0]: (b_[4], b_[5]) for b_ in bw}
R["E"]["tq"] = np.linspace(0, P0num, 2000)
check("E5", "iPRC estimate is bandwidth dependent (book Remark 64): error against phi falls as the stimulus bandwidth grows",
      bw[0][2] > bw[-1][2] + 6, " ; ".join(f"{b_[1]:.0f} Hz: vs phi {b_[2]:.1f} dB, vs P phi {b_[3]:.1f} dB" for b_ in bw))

# =====================================================================================
# F, G. CIM as least squares, and Tikhonov regularization (L13 slides 14-26, book ch. 15)
# =====================================================================================
r = np.random.default_rng(1)
A = r.standard_normal((24, 11)) + 1j * r.standard_normal((24, 11)); y_ = r.standard_normal(24) + 0j
hls = np.linalg.pinv(A) @ y_
hne = np.linalg.solve(A.conj().T @ A, A.conj().T @ y_)
check("F1", "full-rank Phi: pseudo-inverse = normal equations = least-squares minimizer (L13 slide 16)",
      rel(hls, hne) < 1e-10 and rel(hls, np.linalg.lstsq(A, y_, rcond=None)[0]) < 1e-10)
Ad = A.copy(); Ad[:, 10] = Ad[:, 9]
hmin = np.linalg.pinv(Ad) @ y_
lam_small = [np.linalg.solve(Ad.conj().T @ Ad + lm * np.eye(11), Ad.conj().T @ y_) for lm in (1e-6, 1e-9)]
check("F2", "rank-deficient Phi: Phi^+ q is the least-squares solution of smallest norm, and Tikhonov tends to it as lambda -> 0",
      rel(lam_small[1], hmin) < 1e-5, f"lambda = 1e-6: {rel(lam_small[0], hmin):.1e}; 1e-9: {rel(lam_small[1], hmin):.1e}")
lam = 0.7
htk = np.linalg.solve(A.conj().T @ A + lam * np.eye(11), A.conj().T @ y_)
aug = np.linalg.lstsq(np.vstack([A, np.sqrt(lam) * np.eye(11)]), np.concatenate([y_, np.zeros(11)]), rcond=None)[0]
check("G1", "Theorem 32: h = (Phi^H Phi + lambda I)^-1 Phi^H q minimizes ||Phi h - q||^2 + lambda ||h||^2 (equals the augmented least-squares solution)",
      rel(htk, aug) < 1e-10)

# the chapter 15 example: [Filter]-[Ideal IAF], random thresholds delta_k ~ N(delta, (0.1 delta)^2)
s1 = Trig(5, TAU * 25.0)                                   # T = 0.2 s
hfil = dendritic_filter
dt1 = 1e-5
tf = np.arange(0, 0.1 + dt1 / 2, dt1)
tq1 = np.arange(0, s1.T + dt1 / 2, dt1)
hl1 = np.trapz(hfil(tq1)[:, None] * np.conj(s1.E(tq1)), tq1, axis=0)
iaf1 = dict(b=0.3, kappa=1.0, delta=0.005, sign=1)
r2 = np.random.default_rng(7)
stims = []
for i in range(2):
    c = random_coeffs(r2, (11,))
    tu = np.arange(-0.1, s1.T + dt1 / 2, dt1)
    u_ = np.real(s1.E(tu) @ c)
    v_ = fftconvolve(hfil(tf), u_, mode="valid")[: len(tq1)] * dt1
    sc = 0.2 / np.max(np.abs(v_)); stims.append((c * sc, v_ * sc))


def noisy_run(sigma_frac, seed, which=(0, 1)):
    rr = np.random.default_rng(seed)
    P, q = [], []
    for c, v_ in [stims[w] for w in which]:
        nr = dict(iaf1); nr["delta_seq"] = iaf1["delta"] * (1 + sigma_frac * rr.standard_normal(200))
        (sk,) = iaf_run(tq1, [v_], [nr])
        tk = np.concatenate(([0.0], sk))
        I = s1.int_e(tk[:-1], tk[1:])
        P.append(np.sqrt(s1.T) * I * c[None, :]); q.append(iaf1["kappa"] * iaf1["delta"] - iaf1["b"] * np.diff(tk))
    return np.vstack(P), np.concatenate(q)


P0n, q0n = noisy_run(0.0, 0)
e_clean = rel(np.linalg.pinv(P0n) @ q0n, hl1)
check("G2", "noiseless chapter 15 circuit (L = 5, 2 stimuli, b = 0.3, delta = 0.005): least squares identifies Ph",
      e_clean < 1e-3, f"{P0n.shape[0]} measurements for 11 unknowns; error {e_clean:.1e}")
lams = np.logspace(-9, -3, 25)
errs_ls, errs_tk = [], np.zeros((40, len(lams)))
for k in range(40):
    Pn, qn = noisy_run(0.1, 100 + k)
    errs_ls.append(rel(np.linalg.pinv(Pn) @ qn, hl1))
    G = Pn.conj().T @ Pn
    for j, lm in enumerate(lams):
        errs_tk[k, j] = rel(np.linalg.solve(G + lm * np.eye(11), Pn.conj().T @ qn), hl1)
mean_tk = errs_tk.mean(0)
jbest = int(np.argmin(mean_tk))
check("G3", "random thresholds (sd 0.1 delta): Ph is no longer identified loss-free; least squares has an error floor",
      np.mean(errs_ls) > 30 * e_clean, f"mean error over 40 noise draws {np.mean(errs_ls):.3f} ({db(np.mean(errs_ls)):.1f} dB)")
check("G4", "Tikhonov: a well-chosen lambda lowers the mean error, too large a lambda shrinks the estimate (oracle sweep over lambda)",
      mean_tk[jbest] < np.mean(errs_ls) and mean_tk[-1] > mean_tk[jbest],
      f"best lambda {lams[jbest]:.1e}: {db(mean_tk[jbest]):.1f} dB vs least squares {db(np.mean(errs_ls)):.1f} dB; lambda {lams[-1]:.0e}: {db(mean_tk[-1]):.1f} dB")
errs_ls1, errs_tk1 = [], np.zeros((40, len(lams)))
for k in range(40):
    Pn, qn = noisy_run(0.1, 300 + k, which=(0,))
    errs_ls1.append(rel(np.linalg.pinv(Pn) @ qn, hl1))
    G = Pn.conj().T @ Pn
    for j, lm in enumerate(lams):
        errs_tk1[k, j] = rel(np.linalg.solve(G + lm * np.eye(11), Pn.conj().T @ qn), hl1)
mean_tk1 = errs_tk1.mean(0); jb1 = int(np.argmin(mean_tk1))
check("G5", "one stimulus only (about as many measurements as unknowns): least squares amplifies the noise and Tikhonov gains more",
      db(np.mean(errs_ls1)) - db(mean_tk1[jb1]) > db(np.mean(errs_ls)) - db(mean_tk[jbest]),
      f"{Pn.shape[0]} measurements: least squares {db(np.mean(errs_ls1)):.1f} dB, best lambda {lams[jb1]:.1e}: {db(mean_tk1[jb1]):.1f} dB")
R["G"] = dict(lams=lams, mean_tk=mean_tk, ls=np.mean(errs_ls), mean_tk1=mean_tk1, ls1=np.mean(errs_ls1), hl1=hl1, T=s1.T, L=s1.L, Om=s1.Om)
Pn, qn = noisy_run(0.1, 100)
R["G"]["h_ls"] = np.linalg.pinv(Pn) @ qn
R["G"]["h_tk"] = np.linalg.solve(Pn.conj().T @ Pn + lams[jbest] * np.eye(11), Pn.conj().T @ qn)

# =====================================================================================
# X. Numbers used in the practice sheet
# =====================================================================================
pr = lambda *L_: int(np.prod([2 * l + 1 for l in L_]))
check("X1", "mock Q4: L1 = L2 = 4, L3 = 6: unknowns 9*9*13 = 1053; trials >= 81; with 4 spikes per neuron per trial (2 neurons, 6 measurements) trials >= 176",
      pr(4, 4, 6) == 1053 and pr(4, 4) == 81 and math.ceil(1053 / 6) == 176)
check("X2", "MISO counting, M = 3, L = 20 (123 unknowns): nu = 30 -> 5 trials; nu = 60 -> 3; nu = 100 -> ceil(1.23) = 2 < M, so 3",
      [max(math.ceil(123 / nu_), 3) for nu_ in (30, 60, 100)] == [5, 3, 3])
check("X3", "filter memory S = 0.1 s at Omega = 2 pi 50: L >= S Omega / 2 pi = 5, period T = 0.1 s",
      math.isclose(0.1 * TAU * 50 / TAU, 5) and math.isclose(TAU * 5 / (TAU * 50), 0.1))
check("X4", "gammatone ERB at fc = 1 kHz: 0.108 * 1000 + 24.7 = 132.7 Hz", math.isclose(0.108 * 1000 + 24.7, 132.7))
check("X5", "ASDM with kappa = 1, delta = 0.005, b = 1, c = 0.5, Omega = 2 pi 40: 2 kappa delta = 0.01 < (b - c) pi/Omega = 0.00625 fails",
      not (2 * 0.005 < 0.5 * math.pi / (TAU * 40)), f"(b - c) pi / Omega = {0.5*math.pi/(TAU*40):.5f}")

with open(os.path.join(OUT, "g5_results.pkl"), "wb") as f:
    pickle.dump(R, f)
print(f"\nGUIDE 5: {sum(results)}/{len(results)} checks passed")
