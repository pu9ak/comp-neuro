"""Checks for the December 2026 additions to guide 4 (Lectures 10-11), from the course's interactive
textbook (chapter 11 and 12 notebooks):

  A*  how the identification error depends on stimulus bandwidth, number of windows and spike rate
  B*  the van der Pol oscillator with multiplicative input is an ideal IAF; identifying through it
  C*  identification with spike-train inputs, end to end (book Theorem 25)

Circuits are simulated directly; identification uses only the stimuli (or input spike times), the
known neuron parameters and the output spike times. Run:  python3 verify_additions_g4.py
"""
import os, pickle
import numpy as np
from scipy.integrate import solve_ivp

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_out")
os.makedirs(OUT, exist_ok=True)
R = {}
results = []


def check(cid, claim, ok, note=""):
    results.append(bool(ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {cid}: {claim}" + (f"  -> {note}" if note else ""))


relerr = lambda a, b: float(np.sqrt(np.mean((a - b) ** 2) / np.mean(b ** 2)))


def iaf_times(v, tgrid, b, Cd):
    """Ideal IAF on sampled v: spike when int (v + b) reaches C*delta; returns spike times incl. the start."""
    acc = np.concatenate(([0.0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(tgrid)))) + b * (tgrid - tgrid[0])
    out = [tgrid[0]]; base = 0.0
    while True:
        j = np.searchsorted(acc, base + Cd)
        if j >= len(acc): break
        out.append(tgrid[j - 1] + (base + Cd - acc[j - 1]) / (acc[j] - acc[j - 1]) * (tgrid[j] - tgrid[j - 1])); base += Cd
    return np.array(out)


# the filter of guide 4 (support [0, 0.1] s, content near 30 Hz) and the chapter 11 filter
hfun = lambda t: np.where((t >= 0) & (t <= 0.1), 60 * t * np.exp(-t / 0.012) * np.cos(2 * np.pi * 30 * t) * 50, 0.0)
h11 = lambda t: np.where((t >= 0) & (t <= 0.1), 3 * 200 * np.exp(-200 * t) * ((200 * t) ** 3 / 6 - (200 * t) ** 5 / 120), 0.0)

# =====================================================================================
# A. bandlimited CIM (Theorems 17-18, window corollary): error against bandwidth, windows, spike rate
# =====================================================================================
DT = 2e-5
NF = 2 ** 19                                     # periodic grid of 10.5 s
tgrid = np.arange(NF) * DT - 1.5
fgrid = np.fft.fftfreq(NF, DT)
th = np.arange(0, 0.1 + DT / 2, DT)
hs = hfun(th)
Hf = np.fft.fft(np.r_[hs, np.zeros(NF - len(hs))]) * DT
tw = np.arange(0, 0.1 + 1e-4 / 2, 1e-4)          # evaluation grid on the filter's support


def stimulus(F, seed):
    r = np.random.default_rng(seed)
    Uf = (r.normal(size=NF) + 1j * r.normal(size=NF)) * (np.abs(fgrid) < F)
    u = np.real(np.fft.ifft(Uf)); u /= np.abs(u).max()
    v = np.real(np.fft.ifft(np.fft.fft(u) * Hf))                  # periodic (u * h)
    U = np.concatenate(([0.0], np.cumsum((u[1:] + u[:-1]) / 2 * DT)))
    return u, v, U


def proj(F):
    g = lambda t: F * 2 * np.sinc(2 * F * t)                       # sin(Omega t)/(pi t), Omega = 2 pi F
    return np.array([np.trapz(hs * g(x - th), th) for x in tw])


def identify_windows(U, tk, windows, b, Cd, F):
    """Window corollary: N windows of one recording as N trials. Centres c = t_k - tau + T, T = 0.05;
    [G]_lj = int_{t_l}^{t_l+1} u(s - c_j) ds = U(t_l+1 - c_j) - U(t_l - c_j)."""
    Ui = lambda x: np.interp(x, tgrid, U)
    cent, rows_ab = [], []
    for (t1, t2) in windows:
        k = tk[(tk >= t1) & (tk <= t2)]
        cent.append(k - (t1 + t2) / 2 + 0.05); rows_ab.append((k[:-1], k[1:]))
    c_all = np.concatenate(cent)
    a = np.concatenate([r_[0] for r_ in rows_ab]); e = np.concatenate([r_[1] for r_ in rows_ab])
    G = Ui(e[:, None] - c_all[None, :]) - Ui(a[:, None] - c_all[None, :])
    q = Cd - b * (e - a)
    c = np.linalg.pinv(G, rcond=1e-8) @ q
    g = lambda t: F * 2 * np.sinc(2 * F * t)
    return (c[None, :] * g(tw[:, None] - c_all[None, :])).sum(1), len(q)


def wins(N, start=0.5, length=0.6):
    return [(start + i * length, start + (i + 1) * length) for i in range(N)]


# A1: bandwidth sweep, plenty of measurements (10 windows, total rate well above Omega/pi)
bw = []
for F in (10, 20, 30, 40, 60, 80, 100):
    u, v, U = stimulus(F, 100 + F)
    v = 0.5 * v / np.abs(v).max()                                # |v| <= 0.5 < b = 1
    Cd = 1.0 / (0.6 * 2 * F)                                     # rate b/(C delta) = 0.6 * Nyquist per window
    m = tgrid >= 0.0
    tk = iaf_times(v[m], tgrid[m], 1.0, Cd)
    scale = 0.5 / np.abs(np.real(np.fft.ifft(np.fft.fft(u) * Hf))).max()   # v = scale * (u * h)
    hh, nq = identify_windows(U, tk, wins(10), 1.0, Cd, F)
    hh = hh / scale
    Ph = proj(F)
    bw.append((F, relerr(hh, Ph), relerr(hh, hfun(tw)), relerr(Ph, hfun(tw)), nq))
R["A_bw"] = bw
check("A1", "identified filter against bandwidth: error against Ph stays small, error against h falls as Omega grows (Ph -> h)",
      all(r_[1] < 0.02 for r_ in bw) and bw[0][2] > 10 * bw[-1][2],
      " ; ".join(f"{F} Hz: vs Ph {e1:.1e}, vs h {e2:.2f}" for F, e1, e2, _, _ in bw))

# A2/A3: error against the number of windows, for three spike rates (F = 25 Hz, Omega/pi = 50 /s)
F = 25
u, v, U = stimulus(F, 7)
scale = 0.5 / np.abs(v).max(); v = v * scale
Ph25 = proj(F)
curves = {}
for D in (25.0, 50.0, 100.0):
    Cd = 1.0 / D
    m = tgrid >= 0.0
    tk = iaf_times(v[m], tgrid[m], 1.0, Cd)
    curves[D] = [(N, relerr(identify_windows(U, tk, wins(N), 1.0, Cd, F)[0] / scale, Ph25)) for N in range(1, 9)]
R["A_N"] = curves
Nstar = {D: next((N for N, e_ in c_ if e_ < 1e-2), None) for D, c_ in curves.items()}
check("A2", "error against the number of windows N: it collapses once N * D > Omega/pi = 50/s (Theorem 18 with windows as trials)",
      curves[25.0][1][1] > 10 * curves[25.0][3][1],
      "D = 25/s: " + ", ".join(f"N={N}: {e_:.1e}" for N, e_ in curves[25.0][:5]))
check("A3", "higher spike rate, fewer windows needed: the smallest N with error < 1% falls as D rises",
      Nstar[25.0] is not None and Nstar[25.0] >= Nstar[50.0] >= Nstar[100.0] and Nstar[25.0] > Nstar[100.0],
      "smallest N: " + ", ".join(f"D = {int(D)}/s: {Nstar[D]}" for D in curves))

# =====================================================================================
# B. van der Pol oscillator with multiplicative input = ideal IAF (chapter 11 notebook, Example IV)
# =====================================================================================
MU = 20.0
LV, FV = 25, 50.0
OMV = 2 * np.pi * FV
TV = 2 * np.pi * LV / OMV                                # 0.5 s
lsv = np.arange(-LV, LV + 1)
Ev = lambda t: np.exp(1j * np.multiply.outer(np.asarray(t, float), lsv) * OMV / LV) / np.sqrt(TV)


def vdp(tms, y, Ifun, mode):
    y1, y2 = y
    I = Ifun(tms)
    f1 = MU * (y1 - y1 ** 3 / 3 - y2); f2 = y1 / MU
    if mode == "mult":
        return [I * f1, I * f2]
    return [f1 + (I - 1.0) * 20.0, f2]                    # additive: the input pushes y1 directly


def zero_up(tms, y, Ifun, mode):
    return y[0]
zero_up.direction = 1


# limit cycle at I = 1 (ms units): period from consecutive upward zero crossings of y1
s0 = solve_ivp(vdp, (0, 400), [0.5, 0.0], args=(lambda t: 1.0, "mult"), events=zero_up, rtol=1e-10, atol=1e-10, method="LSODA", dense_output=True)
zc = s0.t_events[0]
T_lc = float(np.mean(np.diff(zc[-4:])))                 # ms
y_start = s0.sol(zc[-1])


def trig_coeffs(seed):
    r = np.random.default_rng(seed)
    ul = np.zeros(2 * LV + 1, complex)
    for l in range(0, LV + 1):
        z = r.normal() + 1j * r.normal() if l else r.normal() + 0j
        ul[LV + l] = z; ul[LV - l] = np.conj(z)
    return ul


dtv = 1e-5
tgv = np.arange(0, TV, dtv)
thv = np.arange(0, 0.1, dtv)
h11s = h11(thv)
hl_vdp = np.array([np.trapz(h11s * np.conj(np.exp(1j * l * OMV * thv / LV) / np.sqrt(TV)), thv) for l in lsv])


def vdp_trial(ul, mode, amp=0.5):
    uu = np.real(Ev(tgv) @ ul)
    v = np.real(np.fft.ifft(np.fft.fft(uu) * np.fft.fft(np.r_[h11s, np.zeros(len(tgv) - len(h11s))]))) * dtv   # periodic u * h
    sc = amp / np.abs(v).max(); v = v * sc
    Ifun = lambda tms: 1.0 + np.interp(np.mod(tms / 1e3, TV), tgv, v)
    sol = solve_ivp(vdp, (0, TV * 1e3), y_start, args=(Ifun, mode), events=zero_up, rtol=1e-10, atol=1e-10, method="LSODA", max_step=0.05)
    evs = sol.t_events[0]; evs = evs[evs > 1e-6]                    # the start (a zero crossing) is not re-counted
    tk = np.concatenate(([0.0], evs)) / 1e3                          # seconds; t = 0 is a zero crossing
    a_, e_ = tk[:-1], tk[1:]
    Vc = np.concatenate(([0.0], np.cumsum((v[1:] + v[:-1]) / 2 * dtv)))
    lhs = (np.interp(e_, tgv, Vc) - np.interp(a_, tgv, Vc)) + 1.0 * (e_ - a_)          # int (b + v), b = 1
    I = np.where(lsv == 0, (e_ - a_)[:, None] / np.sqrt(TV),
                 (np.exp(1j * lsv * OMV * e_[:, None] / LV) - np.exp(1j * lsv * OMV * a_[:, None] / LV)) * LV / (1j * np.where(lsv == 0, 1, lsv) * OMV * np.sqrt(TV)))
    Phi = np.sqrt(TV) * I * (ul * sc)[None, :]
    q = T_lc / 1e3 - 1.0 * (e_ - a_)                                 # IAF: kappa = 1, delta = T_lc, b = 1
    return Phi, q, lhs, tk, v, sol


Pv, qv, lhs_all, tks = [], [], [], []
for s_ in range(4):
    P_, q_, lhs, tk, v, sol = vdp_trial(trig_coeffs(5 + s_), "mult")
    Pv.append(P_); qv.append(q_); lhs_all.append(lhs); tks.append(tk)
lhs_all = np.concatenate(lhs_all)
check("B1", "van der Pol with multiplicative input: every interval between upward zero crossings satisfies int (b + v) = T_lc, an ideal IAF t-transform (time change, guide 1 card L3.4)",
      np.max(np.abs(lhs_all - T_lc / 1e3)) < 1e-4 * T_lc / 1e3,
      f"mu = {MU:g}, limit-cycle period T_lc = {T_lc:.3f} ms; {len(lhs_all)} intervals, max relative deviation {np.max(np.abs(lhs_all - T_lc/1e3))/(T_lc/1e3):.1e}")
PV, QV = np.vstack(Pv), np.concatenate(qv)
hv = np.linalg.pinv(PV, rcond=1e-9) @ QV
ev_err = float(np.linalg.norm(hv - hl_vdp) / np.linalg.norm(hl_vdp))
nsp = sum(len(t_) for t_ in tks)
check("B2", "identify the filter through the oscillator with the IAF CIM (kappa = 1, delta = T_lc, b = 1): 4 stimuli, L = 25, 50 Hz",
      ev_err < 1e-2 and np.linalg.matrix_rank(PV, tol=1e-8 * np.linalg.norm(PV, 2)) == 2 * LV + 1,
      f"{nsp} spikes, {PV.shape[0]} measurements for {2*LV+1} unknowns; error against Ph {ev_err:.1e}")
Pa, qa, lha = [], [], []
for s_ in range(4):
    P_, q_, lhs, tk, v, _ = vdp_trial(trig_coeffs(5 + s_), "add", amp=0.5)
    Pa.append(P_); qa.append(q_); lha.append(lhs)
ha = np.linalg.pinv(np.vstack(Pa), rcond=1e-9) @ np.concatenate(qa)
ea = float(np.linalg.norm(ha - hl_vdp) / np.linalg.norm(hl_vdp))
lha = np.concatenate(lha)
check("B3", "condition violated: the same input added to dy1/dt (additive coupling) is not a time change; the IAF decoder no longer fits",
      ea > 10 * ev_err, f"intervals' int(b + v) spread {np.std(lha)/np.mean(lha):.0%} of T_lc; error {ea:.2f}")
R["B"] = dict(T_lc=T_lc, sol_t=sol.t, sol_y=sol.y, tk0=tks[-1], hv=hv, hl=hl_vdp, ha=ha, lhs=lhs_all, lha=lha,
              LV=LV, OMV=OMV, TV=TV, ev_err=ev_err, ea=ea)

# =====================================================================================
# C. spike-train inputs, end to end (book Theorem 25; chapter 12 notebook)
# =====================================================================================
LC, FC = 30, 120.0
OMC = 2 * np.pi * FC
TC = 2 * np.pi * LC / OMC                                 # 0.25 s
lsc = np.arange(-LC, LC + 1)
S = 0.1
dtc = 1e-5
thc = np.arange(0, S + dtc / 2, dtc)
win_ = np.sin(np.pi * thc / S) ** 2
hC = [lambda t: np.where((t >= 0) & (t <= S), np.sin(np.pi * t / S) ** 2 * np.cos(2 * np.pi * 20 * t), 0.0),
      lambda t: np.where((t >= 0) & (t <= S), np.sin(np.pi * t / S) ** 2 * (1.5 - 25 * t), 0.0)]
hlC = [np.array([np.trapz(hh(thc) * np.conj(np.exp(1j * l * OMC * thc / LC) / np.sqrt(TC)), thc) for l in lsc]) for hh in hC]
Ec = lambda t: np.exp(1j * np.multiply.outer(np.asarray(t, float), lsc) * OMC / LC) / np.sqrt(TC)
tgc = np.arange(-0.3, TC, dtc)


def spike_trial(seed, rate=40.0, b=6.0, Cd=0.02):
    r = np.random.default_rng(seed)
    ins = [np.sort(r.uniform(-0.3, TC, r.poisson(rate * (TC + 0.3)))) for _ in range(2)]
    v = np.zeros_like(tgc)
    for sm, hh in zip(ins, hC):
        for sk in sm:
            v += hh(tgc - sk)                                       # true circuit: every spike is a delta
    m = tgc >= 0
    tk = iaf_times(v[m], tgc[m], b, Cd)
    a_, e_ = tk[:-1], tk[1:]
    I = np.where(lsc == 0, (e_ - a_)[:, None] / np.sqrt(TC),
                 (np.exp(1j * lsc * OMC * e_[:, None] / LC) - np.exp(1j * lsc * OMC * a_[:, None] / LC)) * LC / (1j * np.where(lsc == 0, 1, lsc) * OMC * np.sqrt(TC)))
    blocks = []
    for sm in ins:
        sw = sm[(sm >= 0) & (sm < TC)]                              # spikes in the window, each replaced by K(., s_k)
        sl = np.conj(Ec(sw)).sum(0)                                 # <Ps, e_l> = sum_k conj(e_l(s_k))
        blocks.append(np.sqrt(TC) * I * sl[None, :])
    return np.hstack(blocks), Cd - b * (e_ - a_), a_, e_, ins, v[m], tgc[m]


trials = [spike_trial(11 + s_) for s_ in range(6)]
truth = np.concatenate(hlC)


def solve_spk(trs, keep):
    P = np.vstack([t_[0][keep(t_)] for t_ in trs]); q = np.concatenate([t_[1][keep(t_)] for t_ in trs])
    return np.linalg.pinv(P, rcond=1e-9) @ q, P


after_S = lambda t_: t_[2] >= S
hc, Pc = solve_spk(trials, after_S)
ec = float(np.linalg.norm(hc - truth) / np.linalg.norm(truth))
ec1, ec2 = [float(np.linalg.norm(hc[i*(2*LC+1):(i+1)*(2*LC+1)] - hlC[i]) / np.linalg.norm(hlC[i])) for i in range(2)]
check("C1", "Theorem 25: two receptive fields fed by Poisson spike trains into an IAF neuron; spikes replaced by the reproducing kernel; 6 trials, intervals after the filters' memory",
      ec < 0.05, f"{Pc.shape[0]} measurements for {2*(2*LC+1)} unknowns; error against Ph^1 {ec1:.1e}, Ph^2 {ec2:.1e}")
P1 = trials[0][0][after_S(trials[0])]
r1 = int(np.linalg.matrix_rank(P1, tol=1e-8 * np.linalg.norm(P1, 2)))
check("C2", "one trial gives rank at most 2L + 1 < M(2L + 1): N >= M trials are needed (Remark 54)",
      r1 <= 2 * LC + 1, f"one trial: {P1.shape[0]} measurements, rank {r1} of {2*(2*LC+1)}")
hb, _ = solve_spk(trials, lambda t_: np.ones(len(t_[2]), bool))
eb = float(np.linalg.norm(hb - truth) / np.linalg.norm(truth))
check("C3", "condition violated: also using intervals inside the filters' memory [0, S], where spikes before the window and the wrap-around of the kernel matter",
      eb > 3 * ec, f"error {eb:.2f} (after S only: {ec:.1e})")
t0 = trials[0]
vmodel = np.zeros_like(t0[6])
for sm, hl in zip(t0[4], hlC):
    sw = sm[(sm >= 0) & (sm < TC)]
    sl = np.conj(Ec(sw)).sum(0)
    vmodel += np.real(Ec(t0[6]) @ (np.sqrt(TC) * sl * hl))
R["C"] = dict(t=t0[6], v=t0[5], vmodel=vmodel, ins=t0[4], hc=hc, truth=truth, hb=hb, LC=LC, OMC=OMC, TC=TC, S=S, ec=ec, eb=eb)

with open(os.path.join(OUT, "additions_g4_results.pkl"), "wb") as f:
    pickle.dump(R, f)
print(f"\nGUIDE 4 ADDITIONS: {sum(results)}/{len(results)} checks passed")
