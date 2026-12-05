"""Shared numerics for guide 5 (Lectures 12-13) and the final-exam practice sheet.

Trigonometric-polynomial spaces (book ch. 11-13), integrate-and-fire simulators with
self and cross feedback (ch. 8), and the Hodgkin-Huxley neuron (ch. 2, rest at 0 mV).
Every circuit is simulated on a time grid; identification uses only stimuli, known
circuit parameters and spike times.
"""
import numpy as np

TAU = 2 * np.pi


class Trig:
    """One dimension of a trigonometric-polynomial space: order L, bandwidth Om, period T = 2 pi L / Om."""

    def __init__(self, L, Om):
        self.L, self.Om = L, Om
        self.T = TAU * L / Om
        self.ls = np.arange(-L, L + 1)

    def E(self, t):
        """Matrix of basis functions e_l(t) = exp(j l Om t / L) / sqrt(T), rows t, columns l = -L..L."""
        t = np.asarray(t, float)
        return np.exp(1j * np.multiply.outer(t, self.ls) * self.Om / self.L) / np.sqrt(self.T)

    def int_e(self, a, b):
        """int_a^b e_l(t) dt for arrays a, b: rows intervals, columns l."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        out = np.empty((len(a), len(self.ls)), complex)
        for j, l in enumerate(self.ls):
            if l == 0:
                out[:, j] = (b - a) / np.sqrt(self.T)
            else:
                w = 1j * l * self.Om / self.L
                out[:, j] = (np.exp(w * b) - np.exp(w * a)) / (w * np.sqrt(self.T))
        return out

    def int_e_lif(self, a, b, RC):
        """int_a^b e_l(t) exp((t - b)/RC) dt (the leaky-IAF weight), closed form."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        out = np.empty((len(a), len(self.ls)), complex)
        for j, l in enumerate(self.ls):
            w = 1j * l * self.Om / self.L + 1.0 / RC
            out[:, j] = (np.exp(1j * l * self.Om * b / self.L)
                         - np.exp(1j * l * self.Om * a / self.L) * np.exp((a - b) / RC)) / (w * np.sqrt(self.T))
        return out


def hermitian(c):
    """Make an n-d coefficient array (index l -> position l + L on every axis) the coefficients of a real function."""
    return 0.5 * (c + np.conj(np.flip(c)))


def random_coeffs(rng, shape):
    c = rng.standard_normal(shape) + 1j * rng.standard_normal(shape)
    return hermitian(c)


def flipped_space(c, time_axis=-1):
    """u_{-l1,...,-l_{n-1}, l_n}: reverse every axis except time."""
    axes = tuple(i for i in range(c.ndim) if i != (time_axis % c.ndim))
    return np.flip(c, axis=axes) if axes else c


# ---------------------------------------------------------------- test filters (hidden from the identification)
def gabor_drift(X, Tt):
    g = (Tt / 0.012) * np.exp(1 - Tt / 0.012)
    x0 = 0.4 + 2.0 * Tt
    return 40 * g * np.exp(-(X - x0) ** 2 / (2 * 0.12 ** 2)) * np.cos(TAU * 1.5 * (X - x0))


def centre_surround(X, Tt):
    g = (Tt / 0.01) * np.exp(1 - Tt / 0.01) - 0.5 * (Tt / 0.025) * np.exp(1 - Tt / 0.025)
    r = X - 0.5
    return 30 * g * (np.exp(-r ** 2 / (2 * 0.08 ** 2)) - 0.5 * np.exp(-r ** 2 / (2 * 0.2 ** 2)))


def dendritic_filter(tt):
    """Book ch. 11 / HW5 filter: 3 alpha e^{-alpha t}[(alpha t)^3/3! - (alpha t)^5/5!], alpha = 200, on [0, 0.1] s."""
    tt = np.asarray(tt, float)
    return np.where((tt >= 0) & (tt <= 0.1), 3 * 200 * np.exp(-200 * tt) * ((200 * tt) ** 3 / 6 - (200 * tt) ** 5 / 120), 0.0)


# ---------------------------------------------------------------- spike generators
def iaf_run(t, inputs, neurons, fb=None):
    """Integrate-and-fire neurons on the grid t, with optional leak and feedback.

    inputs[j]  : samples of the feedforward signal of neuron j on t (v^j, without bias)
    neurons[j] : dict(b, kappa, delta, sign=+1 (ON, threshold +delta) or -1 (OFF, threshold -delta),
                 RC=None for an ideal IAF)
    fb         : dict {(i, j): (kernel, sign)}; spikes of neuron i enter neuron j's summing junction
                 as sign * kernel(t - t_l), kernel(0) = 0 recommended (no jump inside a step).
    Returns a list of spike-time arrays (the start t[0] is not a spike).
    """
    dt = t[1] - t[0]
    J = len(neurons)
    y = np.zeros(J)
    spikes = [[] for _ in range(J)]
    fb = fb or {}
    W = 0.08  # feedback memory kept (s); kernels used here are negligible beyond it
    def fbval(j, tt):
        s = 0.0
        for (i, jj), (ker, sg) in fb.items():
            if jj != j or not spikes[i]:
                continue
            a = np.asarray(spikes[i][-40:])
            a = a[(a < tt) & (a > tt - W)]
            if a.size:
                s += sg * float(np.sum(ker(tt - a)))
        return s
    prev = np.array([neurons[j]["b"] + inputs[j][0] + fbval(j, t[0]) for j in range(J)])
    for n in range(len(t) - 1):
        t1 = t[n + 1]
        cur = np.array([neurons[j]["b"] + inputs[j][n + 1] + fbval(j, t1) for j in range(J)])
        for j, nr in enumerate(neurons):
            RC = nr.get("RC")
            a = np.exp(-dt / RC) if RC else 1.0
            inc = 0.5 * dt * (prev[j] * a + cur[j]) / nr["kappa"]
            ynew = y[j] * a + inc
            dl = nr["delta_seq"][len(spikes[j])] if "delta_seq" in nr else nr["delta"]
            thr = nr["sign"] * dl
            if (ynew - thr) * nr["sign"] >= 0:
                th = (thr - y[j]) / (ynew - y[j])
                tk = t[n] + th * dt
                spikes[j].append(tk)
                ynew = (1 - th) * dt * cur[j] / nr["kappa"]
            y[j] = ynew
        prev = cur
    return [np.array(s) for s in spikes]


# ---------------------------------------------------------------- Hodgkin-Huxley (rest at 0 mV)
def _an(V): return 0.01 * (10 - V) / np.expm1((10 - V) / 10)
def _bn(V): return 0.125 * np.exp(-V / 80)
def _am(V): return 0.1 * (25 - V) / np.expm1((25 - V) / 10)
def _bm(V): return 4 * np.exp(-V / 18)
def _ah(V): return 0.07 * np.exp(-V / 20)
def _bh(V): return 1 / (np.exp((30 - V) / 10) + 1)
gNa, gK, gL, ENa, EK, EL = 120., 36., 0.3, 120., -12., 10.6


def hh_f(y, I):
    V, m, h, n = y
    return np.array([I - gNa * m**3 * h * (V - ENa) - gK * n**4 * (V - EK) - gL * (V - EL),
                     _am(V) * (1 - m) - _bm(V) * m, _ah(V) * (1 - h) - _bh(V) * h, _an(V) * (1 - n) - _bn(V) * n])


def hh_step(y, I, dt, u0=0.0, u1=0.0):
    """RK4 step; u (mV/ms) is added to dV/dt, linearly interpolated over the step."""
    um = 0.5 * (u0 + u1)
    k1 = hh_f(y, I); k1[0] += u0
    k2 = hh_f(y + dt / 2 * k1, I); k2[0] += um
    k3 = hh_f(y + dt / 2 * k2, I); k3[0] += um
    k4 = hh_f(y + dt * k3, I); k4[0] += u1
    return y + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)


VSPIKE = 40.0  # a spike is the upward crossing of 40 mV (interpolated)


def hh_cycle_start(I, dt):
    """State at an upward crossing of VSPIKE on the limit cycle, and the period (ms)."""
    y = np.array([0.0, 0.05, 0.6, 0.32])
    t, last, per, ystart = 0.0, None, [], None
    for _ in range(int(400 / dt)):
        yn = hh_step(y, I, dt)
        if y[0] < VSPIKE <= yn[0]:
            th = (VSPIKE - y[0]) / (yn[0] - y[0])
            tc = t + th * dt
            if last is not None:
                per.append(tc - last)
            last = tc
            ystart = y + th * (yn - y)
        y, t = yn, t + dt
    return ystart, float(np.mean(per[-5:]))


def hh_next_spike(y0, I, dt, u=None, tmax=40.0):
    """Integrate from a spike state; u(t) (local time, mV/ms) is applied until the next spike. Returns ISI."""
    y, t = y0.copy(), 0.0
    while t < tmax:
        u0 = u(t) if u else 0.0
        u1 = u(t + dt) if u else 0.0
        yn = hh_step(y, I, dt, u0, u1)
        if y[0] < VSPIKE <= yn[0]:
            return t + (VSPIKE - y[0]) / (yn[0] - y[0]) * dt
        y, t = yn, t + dt
    return np.nan
