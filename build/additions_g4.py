"""December 2026 additions to guide 4 (Lectures 10-11), from the course's interactive textbook
(chapter 11 and 12 notebooks): error curves (card L10.6), the van der Pol example derived and simulated
(card L11.4), spike-train inputs end to end (card L11.6).

Starts from the committed guide-4.html (git HEAD) and refuses to run if HEAD already has the additions.
Usage:  NODE_PATH=/path/to/node_modules python3 additions_g4.py
(run verify_additions_g4.py > _out/verify_additions_g4_output.txt and figs_additions_g4.py first)
"""
import html, os, subprocess
from htmltools import Math, figure, table, deriv, disp, add_glossary

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
OUTPUT = open(os.path.join(HERE, "_out", "verify_additions_g4_output.txt")).read()
CODE = open(os.path.join(HERE, "verify_additions_g4.py")).read()
TB = "the course's interactive textbook (repository BMEBW4020-2026)"

g4 = subprocess.run(["git", "show", "HEAD:guide-4.html"], cwd=SITE, capture_output=True, text=True, check=True).stdout
if "Added December 2026" in g4:
    raise SystemExit("guide-4.html at HEAD already contains the additions; check out the commit before them to rebuild")
M = Math()


def once(page, old, new):
    assert page.count(old) == 1, (old[:70], page.count(old))
    return page.replace(old, new, 1)


def append_to_card(page, cid, text, words=None):
    i = page.index(f'<article class="card" id="{cid}">'); j = page.index("</article>", i)
    k = page.rindex("</dl></div>", i, j)
    page = page[:j] + M.collect(text) + page[j:]
    if words:
        page = page[:k] + M.collect("".join(f"<dt>{t}</dt><dd>{d}</dd>" for t, d in words)) + page[k:]
    return page


def extend_q(page, qid, prompt, answer):
    i = page.index(f'data-q="{qid}"')
    p = page.index('</div><details><summary>Show answer</summary>', i)
    page = page[:p] + M.collect(f"<p>{prompt}</p>\n") + page[p:]
    j = page.index("</article>", i)
    m = page.rindex('<p class="meta">Full version', i, j)
    return page[:m] + M.collect(f"<p>{answer}</p>\n") + page[m:]


# ---------------------------------------------------------------- Start tab
g4 = once(g4, "Two unstated conditions turned up and are listed below.</p>\n",
          "Two unstated conditions turned up and are listed below.</p>\n<p class=\"note\"><strong>Added December 2026</strong> from " + TB
          + " (chapter 11 and 12 notebooks): error curves against bandwidth, windows and spike rate in card L10.6; the van der Pol example derived and simulated in card L11.4; spike-train inputs end to end in card L11.6. Nine more checks (A1–A3, B1–B3, C1–C3) at the end of the Verification tab. See “Added in December 2026” below.</p>\n")
start_add = r"""<h2>Added in December 2026</h2>
<p>From """ + TB + r""". The classification map above still lists the van der Pol example and spike-train inputs as KNOW; both are now derived and checked in their cards.</p>
""" + table(["Item", "Tag", "Card"], [
    ["Identification error against stimulus bandwidth, number of windows and spike rate (the book's and slides' error figures)", "checked", "L10.6"],
    ["A van der Pol oscillator with multiplicative input is an ideal IAF with $\\kappa = 1$, $\\delta = T_{lc}$; the CIM identifies filters through it", "PROVE", "L11.4"],
    ["Spike-train inputs end to end (Theorem 25): spikes replaced by the reproducing kernel; only intervals after the filters' memory", "PROVE (checked)", "L11.6"],
])
g4 = once(g4, "<h2>Not verified</h2>", M.collect(start_add) + "<h2>Not verified</h2>")
g4 = once(g4, "<li><strong>The van der Pol oscillator example and spiking-input identification</strong> were not simulated end to end. T7 checks only the reproducing-kernel step.</li>",
          "<li><strong>The van der Pol oscillator example and spiking-input identification</strong>: now simulated end to end (added December 2026; checks B1–B3, C1–C3).</li>")
g4 = once(g4, "<li><strong>The slides' figures</strong> (MSE vs windows, vs bandwidth). Not reproduced.</li>",
          "<li><strong>The slides' figures</strong> (MSE vs windows, vs bandwidth): reproduced in card L10.6 (added December 2026; checks A1–A3).</li>")

# ---------------------------------------------------------------- card L10.6: error curves
add106 = r"""<p><strong>How the error behaves</strong> (added December 2026: the book's and slides' error figures, reproduced after the course's chapter 11 notebook). Three experiments with the window corollary, windows of one recording used as trials, each scored against the filter's projection $\mathcal Ph$ and against $h$ itself:</p>
<ul>
<li><strong>Bandwidth.</strong> With enough measurements, the error against $\mathcal Ph$ stays near $10^{-5}$ from 10 to 100 Hz, while the error against $h$ falls from 98% to 4%. What is identified is always $\mathcal Ph$, and $\mathcal Ph \to h$ as $\Omega$ grows. This is the trend HW6 problem 2 (question 3) asks about.</li>
<li><strong>Windows.</strong> In a 25 Hz band ($\Omega/\pi$ = 50/s) with the neuron firing $D$ = 25 times a second, one window gives 46% error, two give 2.5% ($ND$ = 50, exactly the Nyquist rate), three give $6\times10^{-6}$.</li>
<li><strong>Spike rate.</strong> The smallest number of windows for 1% error is 3, 2 and 1 at $D$ = 25, 50 and 100 per second: $ND$ only has to pass $\Omega/\pi$.</li>
</ul>
""" + figure("b-cim-curves", r"""Guide 4's filter (support 0.1 s, content near 30 Hz), exactly bandlimited random stimuli, an ideal IAF neuron with $b = 1$, windows of 0.6 s. a: ten windows at a total rate six times the Nyquist rate, bandwidths 10 to 100 Hz: the error against $\mathcal Ph$ stays at $10^{-5}$, the error against $h$ falls toward zero (check A1). b: error against the number of windows in a 25 Hz band for three firing rates; each curve drops once $N\cdot D$ passes 50 per second (A2, A3).""") + "\n"
g4 = append_to_card(g4, "card-L10-6", add106)

# ---------------------------------------------------------------- card L11.4: van der Pol
add114 = r"""<p><strong>The van der Pol example, derived and simulated</strong> (added December 2026; slides 28–30; the course's chapter 11 notebook, Example IV). The oscillator is</p>
""" + disp(r"\frac{dy_1}{dt} = I(t)\,\mu\Big(y_1 - \frac{y_1^3}{3} - y_2\Big),\qquad \frac{dy_2}{dt} = I(t)\,\frac{y_1}{\mu},\qquad I(t) = b + v(t),\quad v = u * h,") + r"""<p>so the input multiplies the whole vector field: the multiplicative coupling of guide 1, card L3.4. The oscillator runs along its own limit cycle, on a clock that ticks at rate $b + v(t)$, and a zero-crossing detector fires each time that clock has advanced by one period $T_{lc}$:</p>
""" + disp(r"\int_{t_k}^{t_{k+1}}\big(b + v(s)\big)\,ds = T_{lc}:\qquad \text{an ideal IAF with } \kappa = 1,\ \delta = T_{lc} \text{ and bias } b.") + r"""<p>So the CIM of this card applies unchanged, with $q_k = T_{lc} - b(t_{k+1} - t_k)$.</p>
""" + deriv([
    ("$y(t) = x^o\\big(\\tau(t)\\big)$ with $\\tau(t) = \\int_0^tI(s)\\,ds$ solves the system, where $x^o$ is the limit cycle at $I = 1$", "chain rule: $\\dot y = \\tau'(t)f(x^o(\\tau)) = I(t)f(y)$ (guide 1, card L3.4)"),
    ("Upward zero crossings of $y_1$ happen when $\\tau$ passes the crossing times of $x^o_1$, one per period $T_{lc}$", "$x^o$ is periodic; $\\tau$ increases because $b + v &gt; 0$"),
    ("$\\tau(t_{k+1}) - \\tau(t_k) = T_{lc}$, i.e. $\\int_{t_k}^{t_{k+1}}(b + v) = T_{lc}$", "definition of $\\tau$"),
]) + figure("b-vdp", r"""$\mu = 20$, $b = 1$, period $T_{lc}$ = 34.68 ms; four stimuli from the space with $L = 25$, 50 Hz ($T$ = 0.5 s), the chapter 11 filter. a: $y_1$ and its upward zero crossings. b: $\int(b + v)$ over each interval divided by $T_{lc}$: exactly 1 for multiplicative input (to $4\times10^{-8}$, check B1), scattered by 24% when the same input is added to $dy_1/dt$ instead. c: the filter identified through the oscillator with the IAF CIM from 56 measurements for 51 unknowns: error $2\times10^{-6}$ against $\mathcal Ph$ (B2). With additive input the same decoder fails (B3).""") + "\n"
g4 = append_to_card(g4, "card-L11-4", add114, words=[
    ("Multiplicative coupling (time change)", "The input scales the whole vector field, $\\dot y = I(t)f(y)$: the system moves along its usual orbit on a clock that runs at rate $I(t)$."),
    ("Zero-crossing detector (ZCD)", "Emits a pulse each time a signal crosses zero upward; here it turns the oscillator into a spike train.")])

# ---------------------------------------------------------------- card L11.6: spike-train inputs
add116 = r"""<p><strong>Spike-train inputs end to end</strong> (added December 2026; book Theorem 25; the course's chapter 12 notebook). Record the presynaptic spikes in a window $[0, T]$ and replace each by the reproducing kernel, $\mathcal Ps^m = \sum_{s^m_k\in[0,T)}K(\cdot, s^m_k)$, with coefficients $s^m_l = \sum_k\overline{e_l(s^m_k)}$. The model current is then $v'(t) = \sqrt T\sum_m\sum_lh^m_l\,s^m_l\,e_l(t)$, and each interval of the IAF neuron gives one row:</p>
""" + disp(r"[\Phi^i]_{k,(m,l)} = \sqrt T\,s^{mi}_l\int_{t^i_k}^{t^i_{k+1}}e_l(t)\,dt,\qquad h = [h^1;\dots;h^M] = \Phi^+q,\qquad N \ge M,\ \ n \ge M(2L+1) + N.") + r"""<p>Use only intervals that start after the filters' memory $S$. Before it, the true current contains spikes from before the window, while the model wraps spikes from the end of the window around, because the kernel is periodic.</p>
""" + figure("b-spikes", r"""Two smooth receptive fields (support 0.1 s, content below 45 Hz), Poisson inputs at 40 per second, an ideal IAF neuron at about 300 spikes per second, the space $\Omega = 2\pi\cdot120$ rad/s, $L = 30$ ($T$ = 0.25 s). a: one trial: the true current and the model current agree after the filters' memory (shaded), not inside it; ticks are the two input spike trains. b: six trials, intervals after 0.1 s, 293 measurements for 122 unknowns: both projections identified to $2\times10^{-4}$ (check C1). One trial alone has rank 46, below $2L + 1 = 61$ and far below 122 (C2). Using the intervals inside $[0, 0.1]$ s as well raises the error to 41% (C3).""") + "\n"
g4 = append_to_card(g4, "card-L11-6", add116, words=[
    ("Filters' memory $S$", "The length of the receptive fields' support; the model current with spikes replaced by the kernel is exact only for $t \\ge S$ in the window.")])

# ---------------------------------------------------------------- Pass 2
g4 = extend_q(g4, "q-L10-6", r"<strong>(added)</strong> How does the identification error depend on the stimulus bandwidth, the number of windows and the spike rate?",
              r"<strong>(added)</strong> Against $\mathcal Ph$ it is small whenever $N\cdot D &gt; \Omega/\pi$, at any bandwidth; against $h$ it falls as $\Omega$ grows, because $\mathcal Ph \to h$. In a 25 Hz band at $D$ = 25/s, 3 windows are needed; at 100/s, 1.")
g4 = extend_q(g4, "q-L11-4", r"<strong>(added)</strong> Why can a van der Pol oscillator with multiplicative input be identified with the IAF CIM? What breaks it?",
              r"<strong>(added)</strong> $\dot y = I(t)f(y)$ is a time change, $y(t) = x^o(\int_0^tI)$, so zero crossings come once per period of the clock: $\int_{t_k}^{t_{k+1}}(b + v) = T_{lc}$, an ideal IAF with $\kappa = 1$, $\delta = T_{lc}$. Additive input is not a time change, and the t-transform no longer holds.")
g4 = extend_q(g4, "q-L11-6", r"<strong>(added)</strong> How are receptive fields fed by spike trains identified, and which intervals may be used?",
              r"<strong>(added)</strong> Replace the spikes in $[0, T]$ by $K(\cdot, s_k)$, coefficients $s^m_l = \sum_k\overline{e_l(s^m_k)}$; rows $\sqrt Ts^m_l\int e_l$ per input; stack trials, $h = \Phi^+q$, $N \ge M$. Only intervals after the filters' memory $S$, where the model current equals the true one.")

g4 = add_glossary(g4, [(M.collect(t), M.collect(d), w) for t, d, w in [
    ("Multiplicative coupling (time change)", "The input scales the whole vector field, $\\dot y = I(t)f(y)$: the usual orbit on a clock running at rate $I(t)$.", "L11.4"),
    ("Zero-crossing detector (ZCD)", "Emits a pulse each time a signal crosses zero upward.", "L11.4"),
    ("Filters' memory $S$", "The receptive fields' support length; replacing spikes by the kernel is exact only after it.", "L11.6")]], "")

# ---------------------------------------------------------------- Verification
keep = [l for l in OUTPUT.splitlines() if l.startswith("[PASS]") or l.startswith("[FAIL]") or "GUIDE 4 ADDITIONS" in l]
verif = r"""<h2>Additions, December 2026</h2>
<p>Checks for the material added to cards L10.6, L11.4 and L11.6. Circuits are simulated directly: exactly bandlimited stimuli built on a periodic FFT grid, the van der Pol system by an adaptive ODE solver with exact zero-crossing events, Poisson spike trains through the receptive fields. Identification uses only stimuli or input spike times, the neuron's parameters and its output spikes. 9 checks pass.</p>
""" + table(["Result", "Holds when", "With the condition", "Without it"], [
    ["Window CIM (L10.6)", "$N\\cdot D &gt; \\Omega/\\pi$", "$D$ = 25/s, $N$ = 3: $6\\times10^{-6}$", "$N$ = 1: 46%; $N$ = 2: 2.5%"],
    ["Ph against h (L10.6)", "—", "100 Hz: 4% from $h$", "10 Hz: 98% from $h$"],
    ["van der Pol as an IAF (L11.4)", "input multiplies", "$\\int(b+v) = T_{lc}$ to $4\\times10^{-8}$; error $2\\times10^{-6}$", "additive input: fails"],
    ["Spike-train inputs (L11.6)", "intervals after $S$; $N \\ge M$", "6 trials: $2\\times10^{-4}$", "intervals inside $S$: 41%; 1 trial: rank 46/122"],
]) + f"<h2>Output</h2><pre>{html.escape(chr(10).join(keep))}</pre><h2>Code: verify_additions_g4.py</h2><pre>{html.escape(CODE)}</pre>"
i = g4.index('<section class="view" id="verification">'); j = g4.index("</section>", i)
g4 = g4[:j] + M.collect(verif) + g4[j:]
g4 = M.render(g4)
assert "\x00" not in g4
open(os.path.join(SITE, "guide-4.html"), "w").write(g4)
print("guide-4.html", len(g4), "math", len(M.items))
