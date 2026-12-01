"""Time encoding / decoding toolkit for the guide 2-4 figures. Time in seconds unless noted."""
import numpy as np
from scipy.special import sici

def sinc_g(t, Om):
    t = np.asarray(t, float); out = np.empty_like(t)
    m = np.abs(t) < 1e-12; out[m] = Om / np.pi; out[~m] = np.sin(Om * t[~m]) / (np.pi * t[~m]); return out

def Si(x): return sici(x)[0]

def bandlimited(t, Om, T0, T1, amp=1.0, seed=1, cmax=None):
    """Sum of sincs at Nyquist spacing inside [T0, T1], scaled so max |u| = amp."""
    rng = np.random.default_rng(seed); Tn = np.pi / Om
    centres = np.arange(T0, T1 + 1e-12, Tn); a = rng.standard_normal(len(centres))
    def u(tt):
        tt = np.asarray(tt, float); return sum(ak * sinc_g(tt - ck, Om) * Tn for ak, ck in zip(a, centres))
    grid = np.linspace(T0 - 0.05, T1 + 0.05, 20001); scale = amp / np.abs(u(grid)).max()
    return lambda tt: scale * u(tt)

def iaf_encode(u, b, kd, T0, T1, dt=1e-5, y0=0.0):
    t = np.arange(T0, T1, dt); v = u(t) + b; y = y0; spikes = []
    for j in range(1, len(t)):
        ynew = y + 0.5 * (v[j-1] + v[j]) * dt
        if ynew >= kd:
            frac = (kd - y) / (ynew - y); spikes.append(t[j-1] + frac * dt); ynew = ynew - kd
        y = ynew
    return np.array(spikes)

def lif_encode(u, b, R, C, delta, T0, T1, dt=1e-5):
    t = np.arange(T0, T1, dt); v = u(t) + b; y = 0.0; spikes = []
    for j in range(1, len(t)):
        ynew = y + dt * (0.5 * (v[j-1] + v[j]) - y / R) / C
        if ynew >= delta:
            frac = (delta - y) / (ynew - y); spikes.append(t[j-1] + frac * dt); ynew = 0.0
        y = ynew
    return np.array(spikes)

def asdm_encode(u, b, kd, T0, T1, dt=1e-5):
    """Integrator y in [-kd, kd] (kappa*delta), z = +-b; returns trigger times and initial sign."""
    t = np.arange(T0, T1, dt); uu = u(t); y = -kd; z = -b; trig = []
    for j in range(1, len(t)):
        ynew = y + 0.5 * (uu[j-1] + uu[j] - 2 * z) * dt
        if z < 0 and ynew >= kd: frac = (kd - y) / (ynew - y); trig.append(t[j-1] + frac * dt); z = b; ynew = kd
        elif z > 0 and ynew <= -kd: frac = (-kd - y) / (ynew - y); trig.append(t[j-1] + frac * dt); z = -b; ynew = -kd
        y = ynew
    return np.array(trig)

def G_iaf(tk, Om):
    """[G]_lk = int_{t_l}^{t_{l+1}} g(s - s_k) ds, s_k midpoints."""
    sk = 0.5 * (tk[:-1] + tk[1:]); a = tk[:-1][:, None]; bnd = tk[1:][:, None]
    return (Si(Om * (bnd - sk[None, :])) - Si(Om * (a - sk[None, :]))) / np.pi, sk

def G_weighted(tk, Om, wfun, n=200):
    """[G]_lk = int_{t_l}^{t_{l+1}} w_l(s) g(s - s_k) ds by Gauss-Legendre quadrature."""
    sk = 0.5 * (tk[:-1] + tk[1:]); x, wq = np.polynomial.legendre.leggauss(n)
    G = np.zeros((len(sk), len(sk)))
    for l in range(len(sk)):
        a, bb = tk[l], tk[l+1]; s = 0.5 * (bb - a) * x + 0.5 * (bb + a); ww = 0.5 * (bb - a) * wq * wfun(l, s)
        G[l] = (ww[:, None] * sinc_g(s[:, None] - sk[None, :], Om)).sum(0)
    return G, sk

def decode(G, q, sk, Om, t, rcond=1e-10):
    c = np.linalg.pinv(G, rcond=rcond) @ q
    return (c[None, :] * sinc_g(t[:, None] - sk[None, :], Om)).sum(1), c

def rel_err(u, uh, mask):
    return np.sqrt(np.mean((u[mask] - uh[mask])**2) / np.mean(u[mask]**2))
