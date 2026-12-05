"""Figures for the December 2026 additions to guides 1 and 2. Run verify_additions.py first."""
import os, pickle
import numpy as np
from g5_fig import plt, save, INK, MUTED, RULE, S1, S2, S3

HERE = os.path.dirname(os.path.abspath(__file__))
R = pickle.load(open(os.path.join(HERE, "_out", "additions_results.pkl"), "rb"))


def f_insensitive():
    r = R["R"]
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.1), gridspec_kw=dict(width_ratios=[1.6, 1]))
    ms = r["te"] * 1e3
    ax[0].plot(ms, r["u"], color=INK, lw=2.4, label="u")
    ax[0].plot(ms, r["u_wrong"], color=S2, lw=1.3, label="ordinary decoder, κδ 10% too high")
    ax[0].plot(ms, r["u_ins"], color=S1, lw=1.3, ls="--", label=f"IAF differences: {r['a1']:.2f}u {r['d1']:+.2f}")
    ax[0].plot(ms, r["u_ains"], color=S3, lw=1.1, ls=":", label="ASDM sums: exact")
    ax[0].set_xlim(300, 900); ax[0].set_xlabel("time (ms)"); ax[0].set_title("a  decoding without the threshold")
    ax[0].set_ylim(-0.62, 0.85); ax[0].legend(fontsize=8.5, loc="upper center", ncol=2)
    ax[1].semilogy(r["mis"] * 100, r["e_mis"], "o-", color=S2, ms=3, label="ordinary IAF decoder")
    ax[1].axhline(r["e_ains"], color=S3, ls=":", lw=1.5, label="ASDM, no δ needed")
    ax[1].set_xlabel("error in the assumed κδ (%)"); ax[1].set_ylabel("relative error"); ax[1].set_title("b  sensitivity to the threshold")
    ax[1].legend(fontsize=8.5, loc="center right")
    save(fig, "a-insensitive", "Decoding when the threshold is unknown: the ordinary decoder with a wrong threshold, the IAF difference decoder returning a rescaled and shifted stimulus, and the exact ASDM decoder; and the ordinary decoder's error against the threshold mismatch.")


def f_las():
    r = R["L"]
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.1), gridspec_kw=dict(width_ratios=[1.6, 1]))
    m = (r["tt"] > 0.3) & (r["tt"] < 0.6)
    for q in r["lv15"]:
        ax[0].axhline(q, color=RULE, lw=0.8)
    ax[0].plot(r["tt"][m] * 1e3, r["uu"][m], color=INK, lw=1.8)
    mk = (r["t15"] > 0.3) & (r["t15"] < 0.6)
    ax[0].plot(r["t15"][mk] * 1e3, r["v15"][mk], "o", color=S2, ms=3.5)
    ax[0].grid(False); ax[0].set_xlabel("time (ms)"); ax[0].set_title("a  15 levels: a sample wherever u crosses one")
    NL, n_, gmax, err = zip(*r["sweep"])
    ax[1].semilogy(NL, err, "o-", color=S1)
    ax[1].set_xlabel("number of levels"); ax[1].set_ylabel("relative error"); ax[1].set_title("b  recovery against level count")
    for a_, e_, g_ in zip(NL, err, gmax):
        ax[1].annotate(f"{g_*1e3:.0f} ms", (a_, e_), xytext=(4, 4), textcoords="offset points", fontsize=8.5, color=INK)
    save(fig, "a-las", "A bandlimited stimulus with 15 horizontal levels and a dot at each level crossing; and the recovery error against the number of levels, labelled with the largest gap between crossings.")


def f_hh():
    h = R["H"]
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.0), gridspec_kw=dict(width_ratios=[1.7, 1, 0.8]))
    d = h[2.0]; t = h["teH"]; m = (t > 80) & (t < 320)
    ax[0].plot(t[m], d["true"][m], color=INK, lw=2.4, label="u")
    ax[0].plot(t[m], d["uf"][m], color=S2, lw=1.3, label="one iPRC")
    ax[0].plot(t[m], d["uc"][m], color=S1, lw=1.3, ls="--", label="conditional iPRCs")
    ax[0].set_xlabel("time (ms)"); ax[0].set_ylabel("mV/ms"); ax[0].set_title("a  A = 2 mV/ms"); ax[0].legend(fontsize=8.5, loc="lower left")
    ax[1].plot(d["mid"], d["Itrue"] - 10, "o", color=INK, ms=3.5, label="true mean on interval")
    ax[1].plot(d["mid"], d["Ihat"] - 10, "x", color=S1, ms=5, label="read off the interval")
    ax[1].set_xlabel("time (ms)"); ax[1].set_ylabel("current − I_b (µA/cm²)"); ax[1].set_title("b  operating point"); ax[1].legend(fontsize=8.5)
    A, ns, ef, ec = zip(*h["rows"])
    ax[2].plot(A, np.array(ef) * 100, "o-", color=S2, label="one iPRC"); ax[2].plot(A, np.array(ec) * 100, "o-", color=S1, label="conditional")
    ax[2].set_xlabel("amplitude A (mV/ms)"); ax[2].set_ylabel("error (%)"); ax[2].set_title("c  error"); ax[2].legend(fontsize=8.5)
    save(fig, "a-hh-cond", "Decoding a Hodgkin-Huxley neuron: the stimulus, the one-iPRC estimate and the conditional-iPRC estimate; the operating current read from each interval against the true mean; and the error of both decoders against stimulus amplitude.")


def f_family():
    n = R["N"]
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.0), gridspec_kw=dict(width_ratios=[1.4, 1, 1]))
    styles = {7.0: (INK, "-"), 10.0: (S1, "-"), 20.0: (S2, "-"), 40.0: (S3, "-"), 70.0: (MUTED, "--")}
    for I, (col, ls) in styles.items():
        th, ph, P = n["fam"][I]
        ax[0].plot(th, ph, color=col, ls=ls, lw=1.6, label=f"I = {I:g} (T = {P:.1f} ms)")
    ax[0].set_xlabel("time since the last spike (ms)"); ax[0].set_ylabel("iPRC ψ (ms per mV)"); ax[0].set_title("a  one iPRC per bias current"); ax[0].legend(fontsize=8)
    Is = sorted(n["fam"]); Ps = [n["fam"][I][2] for I in Is]
    ax[1].plot(Is, Ps, "o-", color=S1, ms=4)
    ax[1].set_xlabel("bias current I (µA/cm²)"); ax[1].set_ylabel("period T (ms)"); ax[1].set_title("b  period T(I)")
    i10 = int(np.argmin(np.abs(n["grid"] - 10)))
    ax[1].annotate(f"I = 10: dT/dI = {n['dPdI'][i10]:.3f}\n−∫ψ dt = {-n['int_phi'][i10]:.3f}", (10, n["Pg"][i10]), xytext=(25, 14.2), fontsize=8.5, color=INK,
                   arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    A, e, sft = zip(*n["pif_err"])
    ax[2].plot(A, 100 * np.array(e) / np.array(sft), "o-", color=S2)
    ax[2].set_xlabel("stimulus amplitude A (mV/ms)"); ax[2].set_ylabel("PIF error / spike shift (%)"); ax[2].set_title("c  PIF error grows with A")
    save(fig, "a-iprc-family", "The Hodgkin-Huxley iPRC at five bias currents, the period against bias current with the check dT/dI equals minus the integral of the iPRC, and the PIF model's timing error relative to the spike shift against stimulus amplitude.")


if __name__ == "__main__":
    f_insensitive(); f_las(); f_hh(); f_family()
