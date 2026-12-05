"""Figures for the December 2026 additions to guide 4. Run verify_additions_g4.py first."""
import os, pickle
import numpy as np
from g5_fig import plt, save, INK, MUTED, RULE, S1, S2, S3

HERE = os.path.dirname(os.path.abspath(__file__))
R = pickle.load(open(os.path.join(HERE, "_out", "additions_g4_results.pkl"), "rb"))
h11 = lambda t: np.where((t >= 0) & (t <= 0.1), 3 * 200 * np.exp(-200 * t) * ((200 * t) ** 3 / 6 - (200 * t) ** 5 / 120), 0.0)


def f_cim():
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.1))
    F, eP, eh, _, _ = zip(*R["A_bw"])
    ax[0].semilogy(F, eh, "o-", color=S2, label="against h")
    ax[0].semilogy(F, eP, "o-", color=S1, label="against Ph")
    ax[0].set_xlabel("stimulus bandwidth (Hz)"); ax[0].set_ylabel("relative error"); ax[0].set_title("a  what is identified: Ph, which tends to h")
    ax[0].legend(fontsize=9)
    for D, col in zip((25.0, 50.0, 100.0), (S2, S1, S3)):
        N, e = zip(*R["A_N"][D])
        ax[1].semilogy(N, e, "o-", color=col, label=f"D = {int(D)} spikes/s")
    ax[1].set_xlabel("number of windows N"); ax[1].set_title("b  25 Hz band: N·D must pass Ω/π = 50/s"); ax[1].legend(fontsize=9)
    save(fig, "b-cim-curves", "Identification error against stimulus bandwidth, measured against the projection and against the filter itself; and against the number of windows for three spike rates.")


def f_vdp():
    B = R["B"]
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.0), gridspec_kw=dict(width_ratios=[1.3, 1, 1.2]))
    m = B["sol_t"] < 250
    ax[0].plot(B["sol_t"][m], B["sol_y"][0][m], color=S1, lw=1.4)
    tk = B["tk0"] * 1e3; tk = tk[tk < 250]
    ax[0].plot(tk, np.zeros_like(tk), "o", color=S2, ms=4)
    ax[0].set_xlabel("time (ms)"); ax[0].set_ylabel("y₁"); ax[0].set_title("a  van der Pol, μ = 20, input multiplies")
    Tl = B["T_lc"] / 1e3
    ax[1].plot(np.arange(len(B["lhs"])), B["lhs"] / Tl, "o", color=S1, ms=3.5, label="multiplicative")
    ax[1].plot(np.arange(len(B["lha"])), B["lha"] / Tl, "x", color=S2, ms=4, label="additive")
    ax[1].axhline(1, color=MUTED, lw=0.8); ax[1].set_xlabel("interval"); ax[1].set_ylabel("∫(b + v) / T_lc")
    ax[1].set_title("b  the IAF t-transform"); ax[1].legend(fontsize=9)
    tt = np.linspace(-0.05, 0.2, 800); L, Om, T = B["LV"], B["OMV"], B["TV"]
    E = np.exp(1j * np.multiply.outer(np.mod(tt, T), np.arange(-L, L + 1)) * Om / L) / np.sqrt(T)
    ax[2].plot(tt * 1e3, h11(tt), color=MUTED, ls="--", lw=1.2, label="h")
    ax[2].plot(tt * 1e3, np.real(E @ B["hl"]), color=INK, lw=2.2, label="Ph")
    ax[2].plot(tt * 1e3, np.real(E @ B["hv"]), color=S1, lw=1.2, ls="--", label="identified")
    ax[2].set_xlabel("time (ms)"); ax[2].set_title("c  identified through the oscillator"); ax[2].legend(fontsize=9)
    save(fig, "b-vdp", "A van der Pol oscillator with multiplicative input, its upward zero crossings; the integral of bias plus input over each interval equals the oscillator's period for multiplicative input but not additive; and the filter identified through it.")


def f_spikes():
    C = R["C"]
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.2), gridspec_kw=dict(width_ratios=[1.3, 1]))
    t = C["t"]
    ax[0].axvspan(0, C["S"] * 1e3, color=RULE, alpha=0.6, lw=0)
    ax[0].plot(t * 1e3, C["v"], color=INK, lw=1.8, label="true current")
    ax[0].plot(t * 1e3, C["vmodel"], color=S1, lw=1.2, ls="--", label="spikes → reproducing kernel")
    for k, (sm, col) in enumerate(zip(C["ins"], (S2, S3))):
        sw = sm[(sm >= 0) & (sm < C["TC"])]
        ax[0].plot(sw * 1e3, np.full(len(sw), -2.6 - 0.5 * k), "|", color=col, ms=7)
    ax[0].set_xlabel("time (ms)"); ax[0].set_title("a  one trial; shaded: the filters' memory"); ax[0].legend(fontsize=8.5, loc="upper right")
    tt = np.linspace(-0.02, 0.15, 600); L, Om, T = C["LC"], C["OMC"], C["TC"]
    E = np.exp(1j * np.multiply.outer(np.mod(tt, T), np.arange(-L, L + 1)) * Om / L) / np.sqrt(T)
    n = 2 * L + 1
    for i, col in enumerate((S2, S3)):
        ax[1].plot(tt * 1e3, np.real(E @ C["truth"][i*n:(i+1)*n]), color=INK, lw=2.2 if i == 0 else 2.0)
        ax[1].plot(tt * 1e3, np.real(E @ C["hc"][i*n:(i+1)*n]), color=col, lw=1.2, ls="--", label=f"identified Ph^{i+1}")
    ax[1].set_xlabel("time (ms)"); ax[1].set_title("b  both receptive fields from 6 trials"); ax[1].legend(fontsize=9)
    save(fig, "b-spikes", "One trial with two spiking inputs: the true dendritic current and the current obtained by replacing each spike with the reproducing kernel, which agree after the filters' memory; and the two receptive fields identified from six trials.")


if __name__ == "__main__":
    f_cim(); f_vdp(); f_spikes()
