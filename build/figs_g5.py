"""Figures for guide 5 and the practice sheet. Run verify_g5.py first (it saves the simulation results)."""
import os, pickle
import numpy as np
import diaglib as dg
import re
from diaglib import line, arrow, rect, esc


def txt(x, y, s, size=13, anchor="start", weight=400, cls="dg-t", italic=False):
    """diaglib.txt with superscripts as well: a_{bc}, a_b, a^{bc}, a^b."""
    parts = re.split(r"(_\{[^}]*\}|_[A-Za-z0-9]|\^\{[^}]*\}|\^[A-Za-z0-9])", s)
    out = []
    for p in parts:
        if not p:
            continue
        if p[0] in "_^":
            body = p[2:-1] if p[1] == "{" else p[1:]
            shift = "sub" if p[0] == "_" else "super"
            out.append(f'<tspan baseline-shift="{shift}" font-size="{size*0.72:.1f}">{esc(body)}</tspan>')
        else:
            out.append(esc(p))
    st_ = ' font-style="italic"' if italic else ""
    return (f'<text class="{cls}" x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}"{st_}>{"".join(out)}</text>')
from g5_fig import plt, save, contour_rf, OUT, INK, MUTED, RULE, S1, S2, S3
from g5_common import Trig, TAU, random_coeffs, gabor_drift, dendritic_filter, iaf_run

dg.OUT = OUT
HERE = os.path.dirname(os.path.abspath(__file__))
R = pickle.load(open(os.path.join(HERE, "_out", "g5_results.pkl"), "rb"))


def circle(cx, cy, r=13):
    return (f'<circle class="dg-box" cx="{cx}" cy="{cy}" r="{r}"/>' + line(cx - 6, cy, cx + 6, cy) + line(cx, cy - 6, cx, cy + 6))


# ------------------------------------------------------------------ diagrams
def d_md():
    b = []
    b.append(txt(10, 80, "u_n(x_1, …, x_n)", 14))
    b.append(arrow(128, 75, 168, 75))
    b.append(rect(170, 45, 170, 60, r=12)); b.append(txt(255, 72, "receptive field", 13, "middle")); b.append(txt(255, 92, "h_n(x_1, …, x_{n-1}, t)", 13, "middle"))
    b.append(arrow(340, 75, 420, 75)); b.append(txt(380, 66, "v(t)", 13, "middle", italic=True))
    b.append(circle(435, 75)); b.append(arrow(435, 30, 435, 60)); b.append(txt(435, 24, "b", 13, "middle", italic=True))
    b.append(arrow(448, 75, 488, 75))
    b.append(rect(490, 50, 150, 50)); b.append(txt(565, 72, "leaky IAF", 13, "middle")); b.append(txt(565, 91, "R, C, threshold δ", 12, "middle", cls="dg-tm"))
    b.append(arrow(640, 75, 690, 75))
    for xx in (700, 712, 724):
        b.append(arrow(xx, 75, xx, 55, w=1.4, head=5))
    b.append(txt(740, 80, "(t_k)", 14))
    b.append(txt(170, 140, "integrate over space, convolve in time: v(t) = ∫ h_n(x, s) u_n(x, t − s) dx ds", 12, cls="dg-tm"))
    dg.svg("g5-circuit-md", 790, 150, "".join(b), "A multidimensional stimulus passes through a receptive field; the resulting current v of time drives a leaky integrate-and-fire neuron that emits spike times.")


def d_onoff():
    b = []
    for y, lab in ((95, "u^1(x, y, t)"), (175, "u^2(x, y, t)")):
        b.append(txt(8, y + 5, lab, 13)); b.append(arrow(100, y, 128, y))
    b.append(rect(130, 75, 90, 40, r=10)); b.append(txt(175, 100, "h^1(x, y, t)", 12, "middle"))
    b.append(rect(130, 155, 90, 40, r=10)); b.append(txt(175, 180, "h^2(x, y, t)", 12, "middle"))
    b.append(arrow(220, 95, 262, 128)); b.append(arrow(220, 175, 262, 142)); b.append(circle(275, 135))
    b.append(line(288, 135, 320, 135)); b.append(txt(298, 126, "v(t)", 12, italic=True))
    b.append(arrow(320, 135, 400, 72)); b.append(arrow(320, 135, 400, 198))
    for (cy, lab, sgn, outlab) in ((60, "ON, +δ^1", "+", "(t^1_k)"), (210, "OFF, −δ^2", "−", "(t^2_k)")):
        b.append(circle(413, cy))
        b.append(arrow(426, cy, 456, cy)); b.append(rect(458, cy - 20, 120, 40)); b.append(txt(518, cy + 5, "∫ dt / κ ; " + lab, 12, "middle"))
        b.append(line(578, cy, 690, cy)); b.append(txt(700, cy + 5, outlab, 13))
    b.append(arrow(370, 60, 399, 60)); b.append(txt(356, 64, "b^1", 12, "end"))
    b.append(arrow(370, 210, 399, 210)); b.append(txt(356, 214, "b^2", 12, "end"))
    # self feedback
    b.append(rect(480, 4, 70, 26)); b.append(txt(515, 22, "h^{11}(t)", 12, "middle"))
    b.append(line(640, 60, 640, 17)); b.append(line(640, 17, 550, 17)); b.append(line(480, 17, 413, 17)); b.append(arrow(413, 17, 413, 46))
    b.append(txt(422, 40, "+", 13))
    b.append(rect(480, 240, 70, 26)); b.append(txt(515, 258, "h^{22}(t)", 12, "middle"))
    b.append(line(640, 210, 640, 253)); b.append(line(640, 253, 550, 253)); b.append(line(480, 253, 413, 253)); b.append(arrow(413, 253, 413, 224))
    b.append(txt(422, 238, "−", 14))
    # cross feedback
    b.append(rect(480, 100, 70, 26)); b.append(txt(515, 118, "h^{12}(t)", 12, "middle"))
    b.append(line(660, 60, 660, 113)); b.append(line(660, 113, 550, 113)); b.append(line(480, 113, 440, 113)); b.append(arrow(440, 113, 420, 197))
    b.append(txt(432, 186, "−", 14))
    b.append(rect(480, 145, 70, 26)); b.append(txt(515, 163, "h^{21}(t)", 12, "middle"))
    b.append(line(670, 210, 670, 158)); b.append(line(670, 158, 550, 158)); b.append(line(480, 158, 448, 158)); b.append(arrow(448, 158, 420, 73))
    b.append(txt(437, 92, "+", 13))
    dg.svg("g5-circuit-onoff", 760, 270, "".join(b), "Two spatiotemporal filters summed into v, which drives an ON neuron and an OFF neuron. Each neuron feeds its spikes back to itself and across to the other through temporal filters; the OFF neuron's feedback inputs are subtracted.")


def d_mock():
    b = []
    b.append(txt(4, 140, "u(x, y, t)", 13)); b.append(arrow(74, 135, 100, 135))
    b.append(rect(102, 112, 100, 46, r=10)); b.append(txt(152, 140, "h(x, y, t)", 12, "middle"))
    b.append(line(202, 135, 240, 135)); b.append(txt(210, 126, "v(t)", 12, italic=True))
    b.append(arrow(240, 135, 300, 72)); b.append(arrow(240, 135, 300, 198))
    for cy, lab, outlab in ((60, "IAF 1 : κ^1, δ^1", "(t^1_k)"), (210, "IAF 2 : κ^2, δ^2", "(t^2_k)")):
        b.append(circle(313, cy)); b.append(arrow(326, cy, 356, cy)); b.append(rect(358, cy - 20, 130, 40)); b.append(txt(423, cy + 5, lab, 12, "middle"))
        b.append(line(488, cy, 640, cy)); b.append(txt(668, cy + 5, outlab, 13))
    b.append(arrow(268, 60, 299, 60)); b.append(txt(262, 64, "b^1", 12, "end"))
    b.append(arrow(268, 210, 299, 210)); b.append(txt(262, 214, "b^2", 12, "end"))
    b.append(rect(395, 4, 70, 26)); b.append(txt(430, 22, "h^{11}(t)", 12, "middle"))
    b.append(line(540, 60, 540, 17)); b.append(line(540, 17, 465, 17)); b.append(line(395, 17, 313, 17)); b.append(arrow(313, 17, 313, 46)); b.append(txt(321, 40, "+", 13))
    b.append(rect(395, 240, 70, 26)); b.append(txt(430, 258, "h^{22}(t)", 12, "middle"))
    b.append(line(540, 210, 540, 253)); b.append(line(540, 253, 465, 253)); b.append(line(395, 253, 313, 253)); b.append(arrow(313, 253, 313, 224)); b.append(txt(321, 240, "−", 14))
    # shared feedback H driven by the sum of both trains
    b.append(circle(600, 135)); b.append(arrow(590, 60, 597, 121)); b.append(arrow(590, 210, 597, 149))
    b.append(rect(440, 122, 70, 26)); b.append(txt(475, 140, "H(t)", 12, "middle"))
    b.append(arrow(587, 135, 512, 135)); b.append(line(440, 135, 360, 135))
    b.append(arrow(360, 135, 320, 73)); b.append(arrow(360, 135, 320, 197))
    b.append(txt(330, 98, "−", 14)); b.append(txt(330, 182, "+", 13))
    dg.svg("g5-circuit-mock", 710, 270, "".join(b), "A video passes through one receptive field h; its output v drives two ideal IAF neurons. Each neuron has self-feedback, and both spike trains are summed and fed back through a shared filter H, subtracted at neuron 1 and added at neuron 2.")


def d_bsg():
    b = []
    for y, lab, hl in ((50, "(s^1_k)", "h^1(t)"), (130, "(s^M_k)", "h^M(t)")):
        b.append(txt(8, y + 5, lab, 13)); b.append(arrow(64, y, 110, y)); b.append(rect(112, y - 18, 80, 36, r=8)); b.append(txt(152, y + 5, hl, 12, "middle"))
        b.append(arrow(192, y, 262, 90 + (y - 90) * 0.15))
    b.append(txt(150, 95, "⋮", 16, "middle"))
    b.append(circle(275, 90)); b.append(arrow(288, 90, 348, 90)); b.append(txt(318, 81, "v(t)", 12, "middle", italic=True))
    b.append(rect(350, 60, 190, 60)); b.append(txt(445, 85, "biophysical spike generator", 12, "middle")); b.append(txt(445, 104, "(Hodgkin-Huxley; iPRC φ^1_k)", 12, "middle", cls="dg-tm"))
    b.append(arrow(540, 90, 590, 90)); b.append(txt(598, 95, "(t_k)", 13))
    dg.svg("g5-circuit-bsg", 650, 170, "".join(b), "Presynaptic spike trains pass through temporal receptive fields; their summed current drives a Hodgkin-Huxley spike generator.")


def d_ls():
    b = []
    b.append('<polygon class="dg-mem" points="60,190 420,190 520,110 160,110"/>')
    b.append(txt(60, 207, "plane: the range of Φ (every possible Φh)", 12, cls="dg-tm"))
    b.append(arrow(140, 160, 330, 60, cls="dg-s1")); b.append(txt(336, 54, "q (measured)", 13))
    b.append(arrow(140, 160, 330, 160, cls="dg-s2")); b.append(txt(250, 178, "Φh, h = Φ⁺q", 13, "middle"))
    b.append(line(330, 60, 330, 160, dash="5 4")); b.append(txt(338, 95, "residual q − Φh, ⟂ to the plane", 12))
    b.append(line(330, 150, 320, 150)); b.append(line(320, 150, 320, 160))
    dg.svg("g5-ls", 600, 215, "".join(b), "Least squares as projection: the measured vector q is projected onto the range of Phi; the residual is perpendicular to it.")


# ------------------------------------------------------------------ plots
B = R["B"]
sx, st = Trig(*B["sx"]), Trig(*B["st"])
xg = np.linspace(0, sx.T, 81); tgf = np.linspace(0, st.T, 121)


def synth(coef):
    return np.real(sx.E(xg) @ coef.reshape(len(sx.ls), len(st.ls)) @ st.E(tgf).T)


def f_space():
    fig, ax = plt.subplots(1, 2, figsize=(9.2, 3.0), sharey=True)
    Tm, Xm = np.meshgrid(tgf * 1e3, xg)
    e = np.zeros((5, 7), complex); e[2 + 1, 3 + 2] = 1
    contour_rf(ax[0], Tm, Xm, synth(e + np.conj(np.flip(e))))
    ax[0].set_title("a  one basis pair, e₁,₂ + its conjugate"); ax[0].set_xlabel("time t (ms)"); ax[0].set_ylabel("space x")
    c = random_coeffs(np.random.default_rng(2), (5, 7))
    contour_rf(ax[1], Tm, Xm, synth(c)); ax[1].set_title("b  a random stimulus u(x, t) in H₂"); ax[1].set_xlabel("time t (ms)")
    save(fig, "g5-space", "Contour plots over space and time of a single basis pair and of a random stimulus from the two-dimensional trigonometric space.")


def f_vt():
    fig, ax = plt.subplots(figsize=(9.2, 2.8))
    ax.plot(B["tg"] * 1e3, B["v0"], color=S1, label="v(t)")
    for tk in B["tk0"][1:]:
        ax.plot([tk * 1e3] * 2, [0.45, 0.55], color=S2, lw=1.2)
    ax.text(2, 0.6, f"{len(B['tk0']) - 1} spikes of the leaky IAF in one period (T₂ = {st.T*1e3:.0f} ms)", color=INK, fontsize=10)
    ax.set_xlabel("time (ms)"); ax.set_ylabel("current"); ax.set_ylim(-0.5, 0.75)
    save(fig, "g5-vt", "The receptive field's output current over one period with the spike times of the leaky IAF neuron marked above it.")


def f_rf():
    fig, ax = plt.subplots(1, 4, figsize=(11, 2.9), sharey=True)
    Tm, Xm = np.meshgrid(tgf * 1e3, xg)
    hraw = gabor_drift(Xm, Tm / 1e3) * (Tm <= 100)
    for a_, Z, ttl in zip(ax, (hraw, synth(B["htrue"]), synth(B["hN"]), synth(B["hbad"])),
                          ("a  true h(x, t)", "b  its projection Ph", "c  identified, 5 trials", "d  sign reversal dropped")):
        contour_rf(a_, Tm, Xm, Z); a_.set_title(ttl); a_.set_xlabel("t (ms)")
    ax[0].set_ylabel("space x")
    save(fig, "g5-rf", "Contour plots of the true drifting receptive field, its projection, the identified projection, and the wrong result obtained without the sign reversal.")


def f_rank():
    fig, ax = plt.subplots(1, 2, figsize=(9.2, 3.0))
    n, r = zip(*B["rank_vs_N"]); ax[0].plot(n, r, "o-", color=S1)
    ax[0].axhline(35, color=MUTED, ls="--", lw=1); ax[0].text(5.3, 31.5, "35 unknowns", color=INK, fontsize=10)
    ax[0].set_xlabel("trials N (30+ spikes each)"); ax[0].set_ylabel("rank of Φ"); ax[0].set_title("a  rank grows by 2L₂+1 = 7 per trial")
    k, r = zip(*B["rank_vs_spikes"]); ax[1].plot(k, r, "o-", color=S2)
    ax[1].axhline(7, color=MUTED, ls="--", lw=1); ax[1].text(9, 7.5, "2L₂ + 1 = 7", color=INK, fontsize=10)
    ax[1].set_xlabel("measurements used from one trial"); ax[1].set_title("b  one trial saturates at 7"); ax[1].set_ylim(0, 9)
    save(fig, "g5-rank", "Rank of the measurement matrix against the number of trials, rising by seven per trial up to 35, and against the number of measurements from one trial, saturating at seven.")


def f_onoff():
    Dd = R["D"]
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.0), gridspec_kw=dict(width_ratios=[1.6, 1]))
    m = Dd["tg"] <= 0.15
    ax[0].plot(Dd["tg"][m] * 1e3, Dd["v"][m], color=INK, lw=1.5, label="v(t)")
    for s_, y0, col in ((Dd["s_on"], 0.5, S1), (Dd["s_off"], -0.5, S2)):
        for tk in s_[s_ <= 0.15]:
            ax[0].plot([tk * 1e3] * 2, [y0 - 0.05, y0 + 0.05], color=col, lw=1)
    ax[0].text(2, 0.6, "ON spikes", color=INK, fontsize=10); ax[0].text(2, -0.72, "OFF spikes", color=INK, fontsize=10)
    ax[0].set_ylim(-0.8, 0.75); ax[0].set_xlabel("time (ms)"); ax[0].set_title("a  one trial: v and both spike trains")
    n, r = zip(*Dd["rank_vs_N"]); ax[1].plot(n, r, "o-", color=S1); ax[1].axhline(70, color=MUTED, ls="--", lw=1)
    ax[1].text(5.5, 63, "70 unknowns", color=INK, fontsize=10); ax[1].set_xlabel("trials N"); ax[1].set_ylabel("rank of Φ")
    ax[1].set_title("b  7 per trial, both neurons together")
    save(fig, "g5-onoff", "One trial of the two-input ON-OFF circuit: the current and the ON and OFF spike trains; and the rank of the measurement matrix growing by seven per trial up to seventy.")


def f_spatial():
    C = R["C"]
    s2 = Trig(2, TAU * 2.0); xs = np.linspace(0, 1, 81)
    Xm, Ym = np.meshgrid(xs, xs, indexing="ij")
    syn = lambda h: np.real(s2.E(xs) @ h.reshape(5, 5) @ s2.E(xs).T)
    fig, ax = plt.subplots(1, 3, figsize=(9.6, 3.0), sharey=True)
    hraw = 30 * np.exp(-((Xm - 0.5) ** 2 + (Ym - 0.5) ** 2) / (2 * 0.12 ** 2)) * np.cos(TAU * 1.5 * (0.8 * (Xm - 0.5) + 0.6 * (Ym - 0.5)))
    for a_, Z, ttl in zip(ax, (hraw, syn(C["htrue_sp"]), syn(C["hsp_est"])), ("a  Gabor h(x, y)", "b  projection Ph", "c  identified from 25 images")):
        contour_rf(a_, Xm, Ym, Z); a_.set_title(ttl); a_.set_xlabel("x"); a_.set_aspect("equal")
    ax[0].set_ylabel("y")
    save(fig, "g5-spatial", "A spatial Gabor receptive field, its projection onto the image space and the projection identified from 25 still images.")


def f_iprc():
    E = R["E"]
    fig, ax = plt.subplots(figsize=(7.5, 2.8))
    ax.plot(E["phases"], E["phi"], color=S1)
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.set_xlabel("time since the last spike (ms)"); ax.set_ylabel("iPRC φ¹ (ms per mV)")
    ax.set_title(f"Hodgkin-Huxley, I = 70 µA/cm², period {E['P0']:.2f} ms")
    save(fig, "g5-iprc", "The infinitesimal phase response curve of the Hodgkin-Huxley neuron over one period: near zero during the spike, negative early in recovery, positive before the next spike.")


def f_iprc_id():
    E = R["E"]
    fig, ax = plt.subplots(1, 3, figsize=(11, 3.0))
    for a_, L in zip(ax[:2], (1, 4)):
        est, proj = E["curves"][L]
        a_.plot(E["phases"], E["phi"], color=MUTED, lw=1.3, ls="--", label="φ¹")
        a_.plot(E["tq"], proj, color=S1, label="Pφ¹"); a_.plot(E["tq"], est, color=S2, lw=1.4, label="identified")
        bwhz = [b_[1] for b_ in E["bw"] if b_[0] == L][0]
        a_.set_title(f"{'a' if L == 1 else 'b'}  L = {L}, Ω = 2π·{bwhz:.0f} Hz"); a_.set_xlabel("time (ms)")
    ax[0].legend(fontsize=9, loc="lower right")
    L_, hz, ephi, eP = zip(*E["bw"])
    ax[2].plot(hz, ephi, "o-", color=S2, label="vs φ¹"); ax[2].plot(hz, eP, "o-", color=S1, label="vs Pφ¹")
    ax[2].set_xlabel("stimulus bandwidth (Hz)"); ax[2].set_ylabel("error (dB)"); ax[2].set_title("c  error against bandwidth"); ax[2].legend(fontsize=9)
    save(fig, "g5-iprc-id", "Identified iPRC projections at a low and a moderate stimulus bandwidth, and the identification error against bandwidth, which falls and then levels off.")


def f_noise():
    s1 = Trig(5, TAU * 25.0); dt1 = 1e-5
    tq = np.arange(0, s1.T + dt1 / 2, dt1); tf = np.arange(0, 0.1 + dt1 / 2, dt1)
    c = random_coeffs(np.random.default_rng(7), (11,)); tu = np.arange(-0.1, s1.T + dt1 / 2, dt1)
    from scipy.signal import fftconvolve
    v = fftconvolve(dendritic_filter(tf), np.real(s1.E(tu) @ c), mode="valid")[: len(tq)] * dt1
    v = v * 0.2 / np.max(np.abs(v))
    dl = 0.005 * (1 + 0.1 * np.random.default_rng(3).standard_normal(100))
    y, k, ys, tks = 0.0, 0, [], []
    acc = np.concatenate(([0], np.cumsum(0.5 * dt1 * ((0.3 + v[:-1]) + (0.3 + v[1:])))))
    base = 0.0
    for i in range(len(tq)):
        y = acc[i] - base
        if y >= dl[k]:
            tks.append((tq[i], dl[k])); base = acc[i]; k += 1; y = 0.0
        ys.append(y)
    fig, ax = plt.subplots(figsize=(9.2, 2.8))
    ax.plot(tq * 1e3, np.array(ys) * 1e3, color=S1, lw=1.4)
    ax.axhline(5, color=MUTED, ls="--", lw=1); ax.text(201, 5, "δ", color=INK, va="center")
    for tt, d in tks:
        ax.plot(tt * 1e3, d * 1e3, "o", color=S2, ms=4)
    ax.set_xlabel("time (ms)"); ax.set_ylabel("integrator (×10⁻³)")
    ax.set_title("thresholds δ_k drawn from N(δ, (0.1δ)²): each dot is where a spike was fired")
    save(fig, "g5-noise", "An ideal IAF integrator ramping and resetting; the threshold at which each spike fires scatters around its mean.")


def f_tikhonov():
    G = R["G"]
    s1 = Trig(G["L"], G["Om"]); tt = np.linspace(-0.02, 0.15, 600)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.0))
    ax[0].semilogx(G["lams"], 20 * np.log10(G["mean_tk"]), color=S1, label="2 stimuli (22 meas.)")
    ax[0].axhline(20 * np.log10(G["ls"]), color=S1, ls=":", lw=1)
    ax[0].semilogx(G["lams"], 20 * np.log10(G["mean_tk1"]), color=S2, label="1 stimulus (11 meas.)")
    ax[0].axhline(20 * np.log10(G["ls1"]), color=S2, ls=":", lw=1)
    ax[0].set_xlabel("λ"); ax[0].set_ylabel("mean error vs Ph (dB)"); ax[0].set_title("a  Tikhonov: dotted = least squares (λ = 0)")
    ax[0].legend(fontsize=9, loc="center right")
    syn = lambda h: np.real(s1.E(np.mod(tt, s1.T)) @ h)
    ax[1].plot(tt * 1e3, dendritic_filter(tt), color=MUTED, ls="--", lw=1.2, label="h")
    ax[1].plot(tt * 1e3, syn(G["hl1"]), color=INK, lw=1.6, label="Ph")
    ax[1].plot(tt * 1e3, syn(G["h_ls"]), color=S2, lw=1.2, label="least squares")
    ax[1].plot(tt * 1e3, syn(G["h_tk"]), color=S1, lw=1.2, label="Tikhonov")
    ax[1].set_xlabel("time (ms)"); ax[1].set_title("b  one noisy draw, 2 stimuli"); ax[1].legend(fontsize=9, ncol=2)
    save(fig, "g5-tikhonov", "Mean identification error against the regularization weight for one and two stimuli, and one noisy estimate by least squares and by Tikhonov regularization compared with the projection.")


def f_video():
    V = pickle.load(open(os.path.join(HERE, "_out", "g5_video.pkl"), "rb"))
    sxv, stv = Trig(2, TAU * 2.0), Trig(3, TAU * 20.0)
    xv = np.linspace(0, 1, 41); Exv = sxv.E(xv)
    field = lambda h, tms: np.real(np.einsum("abc,xa,yb,c->xy", h.reshape(5, 5, 7), Exv, Exv, stv.E([tms / 1e3])[0]))
    fig, ax = plt.subplots(3, 3, figsize=(8.4, 7.6), sharex=True, sharey=True)
    Xm, Ym = np.meshgrid(xv, xv, indexing="ij")
    for j, tms in enumerate((10, 30, 50)):
        for i, (h, lab) in enumerate(((V["htrue"], "projection Ph"), (V["hN"], "identified, 25 videos"), (V["hbad"], "sign reversal dropped"))):
            contour_rf(ax[i, j], Xm, Ym, field(h, tms)); ax[i, j].set_aspect("equal")
            if i == 0: ax[i, j].set_title(f"t = {tms} ms")
            if j == 0: ax[i, j].set_ylabel(lab, fontsize=9)
    save(fig, "g5-video", "Slices at three times of a drifting, rotating receptive field's projection, the projection identified from 25 videos, and the mirrored result obtained without the sign reversal.")


def f_bsg():
    Dd = pickle.load(open(os.path.join(HERE, "_out", "g5_bsg.pkl"), "rb"))
    res = Dd["res"]; L, T, OM = Dd["L"], Dd["T"], Dd["OM"]
    tt = np.linspace(-10, 120, 600)
    Et = np.exp(1j * np.multiply.outer(np.mod(tt, T), np.arange(-L, L + 1)) * OM / L) / np.sqrt(T)
    n = 2 * L + 1
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.0), gridspec_kw=dict(width_ratios=[1, 1, 1.1]))
    for k in range(2):
        ax[k].plot(tt, np.real(Et @ Dd["truth"][k*n:(k+1)*n]), color=INK, lw=2.4, label="Ph (truth)")
        ax[k].plot(tt, np.real(Et @ res["conditional_h"][k*n:(k+1)*n]), color=S1, lw=1.3, ls="--", label="conditional iPRCs")
        ax[k].plot(tt, np.real(Et @ res["fixed_h"][k*n:(k+1)*n]), color=S2, lw=1.2, label="one iPRC")
        ax[k].set_xlabel("time (ms)"); ax[k].set_title(f"{'ab'[k]}  receptive field {k+1}")
    ax[0].legend(fontsize=8.5)
    for mode, col, lab in (("conditional", S1, "conditional iPRCs"), ("fixed", S2, "one iPRC"), ("rate only", MUTED, "rate only")):
        N, m_, e_, _ = zip(*res[mode]); ax[2].semilogy(N, e_, "o-", color=col, label=lab)
    ax[2].set_xlabel("trials N"); ax[2].set_ylabel("relative error"); ax[2].set_title("c  error against trials"); ax[2].legend(fontsize=8.5)
    save(fig, "g5-bsg", "Two receptive fields identified through a Hodgkin-Huxley neuron with conditional iPRCs and with a single iPRC, and the error of three decoders against the number of trials.")


if __name__ == "__main__":
    d_md(); d_onoff(); d_mock(); d_bsg(); d_ls()
    f_space(); f_vt(); f_rf(); f_rank(); f_onoff(); f_spatial(); f_iprc(); f_iprc_id(); f_noise(); f_tikhonov(); f_video(); f_bsg()
