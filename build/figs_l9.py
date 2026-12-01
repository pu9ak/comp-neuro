"""Figures for guide 3, Lecture 9 (video encoding)."""
import sys; sys.path.insert(0, "/home/claude/tools")
from figlib import *
from tem import *

def contour_field(ax, X, Y, Z, levels=6):
    mx, mn = Z.max(), Z.min()
    ax.contour(X, Y, Z, levels=np.linspace(mx / levels, mx, levels - 1), colors=[S1], linewidths=1.1)
    if mn < 0: ax.contour(X, Y, Z, levels=np.linspace(mn, mn / levels, levels - 1), colors=[S2], linewidths=1.1, linestyles="solid")
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    for sp_ in ax.spines.values(): sp_.set_visible(False)
    ax.grid(False)

# ---------- L9.1: centre-surround receptive fields ----------
xx = np.linspace(-4, 4, 121); X, Y = np.meshgrid(xx, xx)
dog = lambda r2, sc, ss, d: np.exp(-r2 / (2 * sc**2)) / (2 * np.pi * sc**2) - d * np.exp(-r2 / (2 * ss**2)) / (2 * np.pi * ss**2)
fig, axs = plt.subplots(1, 2, figsize=(7.8, 3.5), gridspec_kw=dict(wspace=0.25, width_ratios=[0.8, 1.2]))
Z = dog(X**2 + Y**2, 0.6, 1.8, 0.9); contour_field(axs[0], X, Y, Z)
axs[0].set_title("a  ON-centre field seen from above"); axs[0].text(0, -3.6, "blue: light here excites · orange: light here inhibits", ha="center", fontsize=8.5)
r = np.linspace(-4, 4, 400); on = dog(r**2, 0.6, 1.8, 0.9)
axs[1].plot(r, on / on.max(), color=S1, lw=2); axs[1].plot(r, -on / on.max(), color=S2, lw=2)
axs[1].axhline(0, color=MUTED, lw=0.8)
axs[1].annotate("ON-centre", (0, 1), xytext=(1.2, 0.9), fontsize=10, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[1].annotate("OFF-centre", (0, -1), xytext=(1.2, -0.9), fontsize=10, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[1].set_title("b  Cross-sections through the centre"); axs[1].set_xlabel("distance from the centre"); axs[1].set_ylabel("weight")
save(fig, "l9-1-centresurround", "Centre-surround receptive field as contours, and the ON-centre and OFF-centre cross-sections")

# ---------- shared 6-pixel video ----------
Om = 2 * np.pi * 40; T1 = 0.4; P = 6
us = [bandlimited(None, Om, 0.05, T1 - 0.05, amp=0.3, seed=20 + p) for p in range(P)]
t = np.linspace(0, T1, 4001); m = (t > 0.08) & (t < T1 - 0.08); ms = t * 1000
U = np.array([up(t) for up in us])

# ---------- L9.2: a video is a set of bandlimited time courses ----------
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.6), gridspec_kw=dict(wspace=0.28, width_ratios=[1.4, 0.6]))
for p in range(P):
    axs[0].plot(ms, U[p] + 0.8 * (P - 1 - p), color=S1, lw=1.2); axs[0].text(-6, 0.8 * (P - 1 - p), f"pixel {p+1}", ha="right", va="center", fontsize=9)
t0 = 0.2; axs[0].axvline(t0 * 1000, color=S2, lw=1.4)
axs[0].set_yticks([]); axs[0].set_xlabel("time (ms)"); axs[0].set_title("a  Six pixels, each a 40 Hz bandlimited signal"); axs[0].set_xlim(0, 400)
vals = [up(t0) for up in us]
axs[1].barh(range(P), vals[::-1], color=S2, height=0.6); axs[1].set_yticks(range(P)); axs[1].set_yticklabels([f"{P - k}" for k in range(P)])
axs[1].axvline(0, color=MUTED, lw=0.8); axs[1].set_title("b  One frame, t = 200 ms"); axs[1].set_xlabel("brightness"); axs[1].set_ylabel("pixel")
save(fig, "l9-2-video", "A six-pixel video as six bandlimited time courses, and the frame at one instant as a bar chart")

# ---------- L9.3: a sampling function in space and time ----------
xs = np.linspace(-3, 3, 241); ts = np.linspace(-0.06, 0.08, 281)
gam = np.exp(-xs**2 / 2) * np.cos(2 * np.pi * 0.75 * xs)
tk0, tk1 = 0.0, 0.02
chi = (Si(Om * (ts - tk0)) - Si(Om * (ts - tk1))) / np.pi
XX, TT = np.meshgrid(ts * 1000, xs); PHI = np.outer(gam, chi)
fig, axs = plt.subplots(1, 3, figsize=(8.6, 3.2), gridspec_kw=dict(wspace=0.35, width_ratios=[0.55, 0.9, 1.4]))
axs[0].plot(gam, xs, color=S1, lw=2); axs[0].axvline(0, color=MUTED, lw=0.8); axs[0].set_title("a  Spatial field γ(x)"); axs[0].set_ylabel("x (space)"); axs[0].set_xticks([])
axs[1].plot(ts * 1000, chi, color=S1, lw=2); axs[1].axvspan(0, 20, color=RULE, alpha=0.6, lw=0); axs[1].set_title("b  Time window χ_k(t)"); axs[1].set_xlabel("t (ms)"); axs[1].set_yticks([])
mx = np.abs(PHI).max(); lv = np.linspace(mx / 6, mx, 5)
axs[2].contour(XX, TT, PHI, levels=lv, colors=[S1], linewidths=1.1); axs[2].contour(XX, TT, PHI, levels=-lv[::-1], colors=[S2], linewidths=1.1, linestyles="solid")
axs[2].set_title("c  Their product φ_k(x, t)"); axs[2].set_xlabel("t (ms)"); axs[2].set_ylabel("x")
save(fig, "l9-3-phi", "A spatial receptive field, a temporal window, and their product: a sampling function localized in space and time")

# ---------- L9.4: recovery needs enough receptive fields ----------
b, kd = 1.5, 0.028
def run(M, seed=3, kd=kd):
    rng = np.random.default_rng(seed); Gam = rng.standard_normal((M, P)); Gam /= np.linalg.norm(Gam, axis=1, keepdims=True)
    spk = []
    for i in range(M):
        v = lambda x, gi=Gam[i]: sum(gi[p] * us[p](x) for p in range(P))
        spk.append(iaf_encode(v, b, kd, 0, T1))
    gram = Gam @ Gam.T; blocks = []
    for i in range(M):
        row = []
        for j in range(M):
            sj = 0.5 * (spk[j][:-1] + spk[j][1:])
            row.append(gram[i, j] * (Si(Om * (spk[i][1:, None] - sj[None, :])) - Si(Om * (spk[i][:-1, None] - sj[None, :]))) / np.pi)
        blocks.append(np.hstack(row))
    Gm = np.vstack(blocks); q = np.concatenate([kd - b * np.diff(s) for s in spk])
    c = np.linalg.pinv(Gm, rcond=1e-8) @ q; Uh = np.zeros_like(U); off = 0
    for j in range(M):
        sj = 0.5 * (spk[j][:-1] + spk[j][1:]); n = len(sj)
        tc = (c[off:off + n][None, :] * sinc_g(t[:, None] - sj[None, :], Om)).sum(1); off += n
        Uh += np.outer(Gam[j], tc)
    err = np.sqrt(np.sum((U - Uh)[:, m]**2) / np.sum(U[:, m]**2))
    return Uh, err, sum(len(s) for s in spk) / T1
Uh12, e12, r12 = run(12); Uh3, e3, r3 = run(3, kd=0.0065)
print("L9.4 M=12 err", e12, "rate", r12, "| M=3 err", e3, "rate", r3, "| needed", P * Om / np.pi)
fig, axs = plt.subplots(1, 2, figsize=(8.4, 4.0), gridspec_kw=dict(wspace=0.15), sharey=True)
for ax, Uh, e, M, rr in [(axs[0], Uh12, e12, 12, r12), (axs[1], Uh3, e3, 3, r3)]:
    for p in range(3):
        off = 0.8 * (2 - p)
        ax.plot(ms, U[p] + off, color=S1, lw=2.6); ax.plot(ms, Uh[p] + off, color=S2, lw=1.2)
        if ax is axs[0]: ax.text(-6, off, f"pixel {p+1}", ha="right", va="center", fontsize=9)
    ax.axvspan(0, 80, color=RULE, alpha=0.5, lw=0); ax.axvspan(320, 400, color=RULE, alpha=0.5, lw=0)
    ax.set_yticks([]); ax.set_xlabel("time (ms)"); ax.set_xlim(0, 400)
    ax.set_title(f"{'a' if M == 12 else 'b'}  {M} fields, {rr:.0f} spikes/s: error " + (sci(e) if e < 0.01 else f"{e:.0%}"))
save(fig, "l9-4-video", "Three of six pixels recovered from twelve random receptive fields, nearly exact, and from three receptive fields, wrong")

# ---------- L9.5: Gabor and DoG families ----------
xx = np.linspace(-4.5, 4.5, 91); X, Y = np.meshgrid(xx, xx); kap = 2 * np.pi * 0.75
def gabor(X, Y): return np.exp(-(4 * X**2 + Y**2) / 8) / np.sqrt(2 * np.pi) * (np.cos(kap * X) - np.exp(-kap**2 / 2))
def rot(f, th, X, Y): return f(X * np.cos(th) + Y * np.sin(th), -X * np.sin(th) + Y * np.cos(th))
fig, axs = plt.subplots(1, 4, figsize=(9.0, 2.8), gridspec_kw=dict(wspace=0.25, width_ratios=[1, 1, 1, 1.3]))
contour_field(axs[0], X, Y, gabor(X, Y)); axs[0].set_title("a  Mother Gabor")
contour_field(axs[1], X, Y, rot(gabor, np.pi / 4, X, Y)); axs[1].set_title("b  Rotated 45°")
contour_field(axs[2], X, Y, gabor(X / 2, Y / 2) / 2); axs[2].set_title("c  Dilated ×2")
sc, ss, d = 1.4, 0.2, 0.9; r = np.linspace(-4, 4, 801)
dg = np.exp(-r**2 / (2 * sc**2)) / (4 * sc**2) - d * np.exp(-r**2 / (2 * ss**2)) / (4 * ss**2)
axs[3].plot(r, dg, color=S1, lw=1.8); axs[3].axhline(0, color=MUTED, lw=0.8)
axs[3].annotate("negative centre:\nan OFF-centre field", (0, dg.min()), xytext=(0.7, dg.min() * 0.55), fontsize=9, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[3].set_title("d  The slides' DoG, cross-section"); axs[3].set_yticks([]); axs[3].set_xlabel("distance")
save(fig, "l9-5-gabor", "Gabor receptive field and its rotated and dilated copies as contours; cross-section of the slides' difference of Gaussians, negative in the centre")
print("Gabor integral", np.trapezoid(np.trapezoid(gabor(X, Y), xx), xx))

# ---------- L9.6: complex cell, quadrature pair ----------
x1 = np.linspace(-6, 6, 1201); tt = np.linspace(0, 1, 501)
ge = np.exp(-x1**2 / 2) * np.cos(kap * x1); go = np.exp(-x1**2 / 2) * np.sin(kap * x1)
re_ = np.array([np.trapezoid(ge * np.cos(kap * x1 - 2 * np.pi * 2 * t_), x1) for t_ in tt])
ro_ = np.array([np.trapezoid(go * np.cos(kap * x1 - 2 * np.pi * 2 * t_), x1) for t_ in tt])
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.3), gridspec_kw=dict(wspace=0.3))
axs[0].plot(tt * 1000, re_, color=S1, lw=1.8); axs[0].plot(tt * 1000, ro_, color=S2, lw=1.8)
axs[0].annotate("even filter", (125, re_[np.argmin(abs(tt - 0.125))]), xytext=(150, 2.1), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].annotate("odd filter", (375, ro_[np.argmin(abs(tt - 0.375))]), xytext=(400, -2.3), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[0].set_ylim(-2.7, 2.7); axs[0].set_title("a  Even and odd fields, drifting grating"); axs[0].set_xlabel("time (ms)")
axs[1].plot(tt * 1000, re_**2, color=S1, lw=1.0); axs[1].plot(tt * 1000, ro_**2, color=S2, lw=1.0); axs[1].plot(tt * 1000, re_**2 + ro_**2, color=INK, lw=2.4)
axs[1].annotate("sum of squares: constant", (500, (re_**2 + ro_**2)[250]), xytext=(450, 1.9), fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
axs[1].set_ylim(0, 2.1); axs[1].set_title("b  Squared and summed"); axs[1].set_xlabel("time (ms)")
save(fig, "l9-6-complex", "Even and odd Gabor responses to a drifting grating oscillate in quadrature; their squares sum to a constant, independent of the grating's position")
