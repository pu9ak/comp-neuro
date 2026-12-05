"""Guide 5, checks V1-V3: identifying a 3-D (x, y, t) receptive field (book Theorem 27; the course's
chapter 13 notebook). Run:  python3 verify_g5_video.py   (NumPy; about 15 s)

A video u(x, y, t) in H3 (L1 = L2 = 2 in space, L3 = 3 in time: 175 unknowns) passes through a drifting,
rotating Gabor receptive field; v(t) is computed by direct numerical convolution over a 41 x 41 pixel grid;
an ideal IAF neuron encodes it. Identification uses only the videos' coefficients and the spike times.
"""
import os, pickle, time
import numpy as np
from g5_common import Trig, TAU, iaf_run, hermitian

results = []


def check(cid, claim, ok, note=""):
    results.append(bool(ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {cid}: {claim}" + (f"  -> {note}" if note else ""))


t0 = time.time()
sx, sy, st = Trig(2, TAU * 2.0), Trig(2, TAU * 2.0), Trig(3, TAU * 20.0)     # T1 = T2 = 1, T3 = 0.15 s
D = 5 * 5 * 7
S = 0.1
dt = 1e-4
xg = np.linspace(0, 1, 41)
sg = np.arange(0, S + dt / 2, dt)
tg = np.arange(0, st.T + dt / 2, dt)


def rf(X, Y, Tt):
    g = (Tt / 0.012) * np.exp(1 - Tt / 0.012)
    th = 0.6 + 8 * Tt                                         # rotating
    x0 = 0.4 + 2 * Tt                                         # drifting
    xr = (X - x0) * np.cos(th) + (Y - 0.35) * np.sin(th)
    return 40 * g * np.exp(-((X - x0) ** 2 + (Y - 0.35) ** 2) / (2 * 0.12 ** 2)) * np.sin(TAU * 1.5 * xr)   # odd phase, off centre


X, Y, Tt = np.meshgrid(xg, xg, sg, indexing="ij")
H = rf(X, Y, Tt)                                              # 41 x 41 x 1001
Ex, Ey, Es = sx.E(xg), sy.E(xg), st.E(sg)
# quadrature weights: trapezoid in each dimension
wx = np.full(len(xg), xg[1] - xg[0]); wx[[0, -1]] /= 2
ws = np.full(len(sg), dt); ws[[0, -1]] /= 2
htrue = np.einsum("xys,x,y,s,xa,yb,sc->abc", H, wx, wx, ws, np.conj(Ex), np.conj(Ey), np.conj(Es), optimize=True).reshape(D)

rng = np.random.default_rng(3)


def video_coeffs():
    c = rng.standard_normal((5, 5, 7)) + 1j * rng.standard_normal((5, 5, 7))
    return hermitian(c)


tu = np.arange(-S, st.T + dt / 2, dt)
Et = st.E(tu)
Hf = np.fft.rfft(H, n=len(tu) + len(sg), axis=2)


def v_direct(c):
    U = np.real(np.einsum("abc,xa,yb,tc->xyt", c, Ex, Ey, Et, optimize=True))          # 41 x 41 x len(tu)
    conv = np.fft.irfft(np.fft.rfft(U, n=len(tu) + len(sg), axis=2) * Hf, axis=2)[:, :, len(sg) - 1:len(sg) - 1 + len(tg)] * dt
    return np.einsum("xyt,x,y->t", conv, wx, wx)


def rows(c, tk, flip=True):
    cc = np.flip(c, axis=(0, 1)) if flip else c                                          # u_{-l1,-l2,l3}
    I = st.int_e(tk[:-1], tk[1:])
    return np.sqrt(st.T) * (I[:, None, None, :] * cc[None, :, :, :]).reshape(len(tk) - 1, D)


iafp = dict(b=1.0, kappa=1.0, delta=0.003, sign=1)
P, q, Pnf, nspk = [], [], [], []
for i in range(30):
    c = video_coeffs()
    v = v_direct(c)
    sc = 0.4 / np.abs(v).max(); c, v = c * sc, v * sc
    (sp,) = iaf_run(tg, [v], [iafp])
    tk = np.concatenate(([0.0], sp))
    P.append(rows(c, tk)); Pnf.append(rows(c, tk, flip=False)); q.append(iafp["kappa"] * iafp["delta"] - iafp["b"] * np.diff(tk)); nspk.append(len(sp))
res = {}
for N in (24, 25, 30):
    PP, qq = np.vstack(P[:N]), np.concatenate(q[:N])
    h = np.linalg.pinv(PP, rcond=1e-9) @ qq
    s_ = np.linalg.svd(PP, compute_uv=False)
    res[N] = (int((s_ > 1e-8 * s_[0]).sum()), float(np.linalg.norm(h - htrue) / np.linalg.norm(htrue)))
hN = np.linalg.pinv(np.vstack(P[:25]), rcond=1e-9) @ np.concatenate(q[:25])
hbad = np.linalg.pinv(np.vstack(Pnf[:25]), rcond=1e-9) @ np.concatenate(q[:25])
e_bad = float(np.linalg.norm(hbad - htrue) / np.linalg.norm(htrue))
r1 = np.linalg.matrix_rank(P[0], tol=1e-8 * np.linalg.norm(P[0], 2))
out = dict(res=res, e_bad=e_bad, rank1=int(r1), nspk=nspk, runtime=time.time() - t0, htrue=htrue, hN=hN, hbad=hbad)
check("V1", "video receptive field (L1 = L2 = 2, L3 = 3: 175 unknowns): N = (2L1+1)(2L2+1) = 25 videos identify Ph3; 24 do not",
      res[25][0] == D and res[25][1] < 1e-2 and res[24][0] == 24 * 7,
      f"25 videos: rank {res[25][0]}, error {res[25][1]:.1e}; 24 videos: rank {res[24][0]}, error {res[24][1]:.2f}; 30 videos: error {res[30][1]:.1e}; {min(nspk)}-{max(nspk)} spikes per video")
check("V2", "one video gives rank 2L3 + 1 = 7, however many spikes", r1 == 7, f"rank {r1}")
check("V3", "sign reversal dropped (u_{l1,l2,l3} in place of u_{-l1,-l2,l3}): the field comes out mirrored", e_bad > 0.3, f"error {e_bad:.2f}")
pickle.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_out", "g5_video.pkl"), "wb"))
print(f"\nGUIDE 5 VIDEO: {sum(results)}/{len(results)} checks passed")
