"""Guide 5, checks S1-S3: receptive fields fed by spike trains, in front of a Hodgkin-Huxley neuron
(book Theorem 31; the course's chapter 14 notebook, section 9). Run:  python3 verify_g5_bsg.py  (about 70 s)

Units: ms, mV, uA/cm^2 (HH with book constants, rest at 0 mV, as in guides 1, 2, 5).
Two Poisson spike trains (40/s) pass through two smooth temporal receptive fields; their summed current
rides on a bias I_b = 10 and drives the HH neuron. Identification uses only the input spike times, the
neuron's precomputed iPRC family (Winfree's method) and the output spike times:
  conditional : each interval gets the iPRC of the limit cycle whose period equals that interval
  fixed       : one iPRC, at the bias (Theorem 31 with a single phi^1)
  rate only   : the interval length alone gives the mean current (no iPRC weighting)
"""
import os, pickle, time
import numpy as np
from g5_common import hh_step, hh_cycle_start

results = []


def check(cid, claim, ok, note=""):
    results.append(bool(ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {cid}: {claim}" + (f"  -> {note}" if note else ""))


t0 = time.time()
DT = 0.01
I_B = 10.0


def iprc_winfree(I, dphase=0.1, eps=0.05):
    y0, _ = hh_cycle_start(I, DT)
    th = np.arange(dphase, 40.0, dphase)
    Y = np.repeat(y0[:, None], len(th) + 1, axis=1)
    kick_at = np.concatenate([np.round(th / DT).astype(int), [-1]])
    done = np.full(Y.shape[1], np.nan); tcur = 0.0
    for nstep in range(int(60 / DT)):
        hit = kick_at == nstep
        if hit.any(): Y[0, hit] += eps
        Yn = hh_step(Y, I, DT)
        cr = (Y[0] < 40.0) & (Yn[0] >= 40.0) & np.isnan(done) & (tcur > 1.0)
        if cr.any(): done[cr] = tcur + (40.0 - Y[0, cr]) / (Yn[0, cr] - Y[0, cr]) * DT
        Y, tcur = Yn, tcur + DT
        if not np.isnan(done[-1]) and np.all(~np.isnan(done[:-1][th < done[-1]])): break
    P = done[-1]; keep = th < P - dphase / 2
    return np.concatenate(([0.0], th[keep], [P])), np.concatenate(([0.0], (P - done[:-1][keep]) / eps, [0.0])), P, y0


grid = np.round(np.arange(7.0, 13.51, 0.25), 3)
fam = {I: iprc_winfree(I) for I in grid}
Pg = np.array([fam[I][2] for I in grid])
phase = np.linspace(0, 1, 400)
fam_norm = np.array([np.interp(phase * fam[I][2], fam[I][0], fam[I][1]) for I in grid])
y_start = fam[I_B][3]
t_family = time.time() - t0


def iprc_at(I):
    j = int(np.clip(np.searchsorted(grid, I) - 1, 0, len(grid) - 2)); w = (I - grid[j]) / (grid[j + 1] - grid[j])
    row = (1 - w) * fam_norm[j] + w * fam_norm[j + 1]; P = (1 - w) * Pg[j] + w * Pg[j + 1]
    return lambda t: np.interp(t / P, phase, row, right=0.0)


Ifrom = lambda T: np.interp(T, Pg[::-1], grid[::-1])

# trigonometric space (ms): 50 Hz = 0.05 cycles/ms, T = 240 ms -> L = 12
L = 12; T = 240.0; OM = 2 * np.pi * L / T
ls = np.arange(-L, L + 1)
E = lambda t: np.exp(1j * np.multiply.outer(np.asarray(t, float), ls) * OM / L) / np.sqrt(T)
S = 80.0
hfs = [lambda t: np.where((t >= 0) & (t <= S), 0.7 * np.sin(np.pi * t / S) ** 2 * np.cos(2 * np.pi * 0.012 * t), 0.0),
       lambda t: np.where((t >= 0) & (t <= S), 0.7 * np.sin(np.pi * t / S) ** 2 * (1 - 2 * t / S), 0.0)]
thq = np.linspace(0, S, 4001)
hl = [np.trapz(hf(thq)[:, None] * np.conj(E(thq)), thq, axis=0) for hf in hfs]
truth = np.concatenate(hl)

NTR = 20
rng = np.random.default_rng(31)
tg = np.arange(-100.0, T, DT)
ins = [[np.sort(rng.uniform(-100, T, rng.poisson(0.04 * (T + 100)))) for _ in range(2)] for _ in range(NTR)]
V = np.zeros((NTR, len(tg)))
for i in range(NTR):
    for sm, hf in zip(ins[i], hfs):
        for sk in sm:
            V[i] += hf(tg - sk)
Y = np.repeat(y_start[:, None], NTR, axis=1)
spk = [[] for _ in range(NTR)]
for n in range(len(tg) - 1):
    Yn = hh_step(Y, I_B, DT, V[:, n], V[:, n + 1])
    cr = np.where((Y[0] < 40.0) & (Yn[0] >= 40.0))[0]
    for i in cr:
        spk[i].append(tg[n] + (40.0 - Y[0, i]) / (Yn[0, i] - Y[0, i]) * DT)
    Y = Yn
t_sim = time.time() - t0 - t_family
Imin, Imax = I_B + V.min(), I_B + V.max()

xs = np.linspace(0, 1, 201)


def rows_for(i, mode):
    tk = np.array(spk[i]); tk = tk[tk >= S]                       # intervals that start after the filters' memory
    a_, e_ = tk[:-1], tk[1:]
    d_ = e_ - a_
    sl = [np.conj(E(sm[(sm >= 0) & (sm < T)])).sum(0) for sm in ins[i]]
    R_, q_ = [], []
    for k in range(len(a_)):
        x = a_[k] + d_[k] * xs
        if mode == "conditional":
            Ih = Ifrom(d_[k]); w = iprc_at(Ih)(x - a_[k]); qk = (Ih - I_B) * np.trapz(w, x)
        elif mode == "fixed":
            w = np.interp(x - a_[k], fam[I_B][0], fam[I_B][1], right=0.0); qk = fam[I_B][2] - d_[k]
        else:
            Ih = Ifrom(d_[k]); w = np.ones_like(x); qk = (Ih - I_B) * d_[k]
        integ = np.trapz(w[:, None] * E(x), x, axis=0)
        R_.append(np.concatenate([np.sqrt(T) * s * integ for s in sl])); q_.append(qk)
    return np.array(R_), np.array(q_)


res = {}
for mode in ("conditional", "fixed", "rate only"):
    curve = []
    for N in (2, 4, 8, 12, 16, 20):
        blocks = [rows_for(i, mode) for i in range(N)]
        P = np.vstack([b_[0] for b_ in blocks]); q = np.concatenate([b_[1] for b_ in blocks])
        h = np.linalg.pinv(P, rcond=1e-8) @ q
        curve.append((N, P.shape[0], float(np.linalg.norm(h - truth) / np.linalg.norm(truth)),
                      [float(np.linalg.norm(h[j*(2*L+1):(j+1)*(2*L+1)] - hl[j]) / np.linalg.norm(hl[j])) for j in range(2)]))
    res[mode] = curve
    res[mode + "_h"] = h
out = dict(res=res, truth=truth, L=L, T=T, OM=OM, S=S, Pg=Pg, grid=grid, Irange=(Imin, Imax),
           nspk=[len(s_) for s_ in spk], t_family=t_family, t_sim=t_sim, runtime=time.time() - t0)
ec = {m: res[m][-1][2] for m in ("conditional", "fixed", "rate only")}
blocks1 = rows_for(0, "conditional")[0]
r1 = int(np.linalg.matrix_rank(blocks1, tol=1e-8 * np.linalg.norm(blocks1, 2))) if len(blocks1) else 0
check("S1", f"Theorem 31 with conditional iPRCs: two receptive fields fed by Poisson spike trains, identified through a Hodgkin-Huxley neuron ({NTR} trials)",
      ec["conditional"] < 0.1 and Imin >= grid[0] and Imax <= grid[-1],
      f"current {Imin:.2f}-{Imax:.2f} uA/cm^2 (iPRC family {grid[0]:g}-{grid[-1]:g}); {res['conditional'][-1][1]} measurements for {2*(2*L+1)} unknowns; error {ec['conditional']:.1e} "
      f"(Ph^1 {res['conditional'][-1][3][0]:.1e}, Ph^2 {res['conditional'][-1][3][1]:.1e}); " + ", ".join(f"N={N}: {e_:.0%}" for N, _, e_, _ in res["conditional"]))
check("S2", "one iPRC (at the bias) for every interval is not enough; the interval length alone (rate) is far worse",
      ec["fixed"] > 3 * ec["conditional"] and ec["rate only"] > ec["fixed"],
      f"one iPRC: {ec['fixed']:.0%}; rate only: {ec['rate only']:.0%}")
check("S3", "one trial gives rank below M(2L + 1): several trials are needed", r1 < 2 * (2 * L + 1), f"one trial: {len(blocks1)} measurements, rank {r1} of {2*(2*L+1)}")
pickle.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_out", "g5_bsg.pkl"), "wb"))
print(f"\nGUIDE 5 SPIKE GENERATOR: {sum(results)}/{len(results)} checks passed")
