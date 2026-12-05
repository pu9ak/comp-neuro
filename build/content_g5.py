r"""Text of guide 5 (Lectures 12-13; book ch. 13-15, with ch. 12 for the MISO block structure).

Math between $...$ (inline) and $$...$$ (display, put inside <p class="katex-block">). Figures: {FIG:name|caption}.
"""

TITLE = "Lectures 12–13 Study Guide"
BRAND = "Lectures 12–13"
LECTURES = [12, 13]
KEY = "w4020-l12-13-ticks"


def deriv(rows):
    body = "".join(f"<tr>\n<td>{i}</td>\n<td>{s}</td>\n<td>{w}</td>\n</tr>\n" for i, (s, w) in enumerate(rows, 1))
    return ('<p><strong>Derivation.</strong></p>\n<div class="tw"><table>\n<thead>\n<tr>\n<th>#</th>\n<th>Step</th>\n<th>Why</th>\n</tr>\n</thead>\n<tbody>\n'
            + body + "</tbody>\n</table></div>\n")


def table(head, rows):
    h = "".join(f"<th>{c}</th>\n" for c in head)
    b = "".join("<tr>\n" + "".join(f"<td>{c}</td>\n" for c in r) + "</tr>\n" for r in rows)
    return f'<div class="tw"><table>\n<thead>\n<tr>\n{h}</tr>\n</thead>\n<tbody>\n{b}</tbody>\n</table></div>\n'


def disp(tex):
    return f'<p class="katex-block">$${tex}$$</p>\n'


# =====================================================================================  START
START = r"""<h1>Start here</h1><p>This guide covers the Lecture 12 and 13 decks (146 slides) using book chapters 13, 14 and 15 as the source statements, with chapter 12 for the MISO block structure that Lecture 12 reviews. Lecture 12 takes channel identification to receptive fields of several dimensions (space, spectrum, time) and to the spike generator itself (identifying a Hodgkin-Huxley neuron's iPRC). Lecture 13 recasts the identification machine as least squares, adds measurement noise, and solves it with Tikhonov regularization; its second half (slides 27–84) is a course review, mapped at the end of the Lecture 13 tab. Every identification method was simulated and run from spike times alone: 38 checks pass. Two printed formulas are wrong (one on the slides, one on the slides and in the book); both are listed below with the evidence.</p>
<p class="note"><strong>For the final.</strong> The final crib sheet covers chapters 6–13. Chapter 14 (iPRC identification, cards L12.6–L12.8) and chapter 15 (noise and Tikhonov, cards L13.2–L13.3) have no formulas on it, so expect them at most as short conceptual questions. The exam-style practice is on the separate <a href="practice.html">practice sheet</a>.</p>
<h2>How to use it</h2>
{START_NOTE}
<ol>
<li><strong>Pass 1:</strong> Lecture 12, then Lecture 13.</li>
<li><strong>Gap:</strong> ideally a night.</li>
<li><strong>Pass 2</strong> on a blank page; tick only what you produced cleanly.</li>
<li><strong>Repeat Pass 2</strong> until every prompt is ticked on two separate days.</li>
</ol>
<p>Tags: <span class="chip PROVE">PROVE</span> <span class="chip KNOW">KNOW</span> <span class="chip DEFINITION">DEFINITION</span> <span class="chip ASSUMPTION">ASSUMPTION</span> <span class="chip EMPIRICAL">EMPIRICAL</span>.</p>
<p><strong>Prerequisites.</strong> Lectures 10–11 guide, cards L10.3, L10.4, L11.1, L11.2, L11.5, L11.6; Lectures 6–7 guide, cards L7.4 (least squares), L7.6 and L7.7 (feedback, ON-OFF); Lectures 2–5 guide, cards L4.5 and L4.6 (iPRC, PIF neuron).</p>
<p><strong>The one idea of both lectures.</strong> Whatever the stimulus dimension and whatever the spike generator, each interspike interval gives one number $q_k$ computed from spike times, and that number is a bounded linear functional of the unknown: $q_k = \mathcal L_k(\mathcal Ph)$. So the measurement matrix is the functional evaluated on the basis, $[\Phi]_{kl} = \mathcal L_k(e_l)$, and identification is solving $\Phi h = q$: by the pseudo-inverse when the data are clean, by Tikhonov regularization when they are noisy.</p>
<h2>What the slides assume but never state</h2>
<ul>
<li><strong>Stimuli are real.</strong> Then $u_{-\mathbf l} = \overline{u_{\mathbf l}}$ for the whole index vector, and the sign-reversed coefficient $u_{-l_1,\dots,-l_{n-1},l_n}$ of card L12.3 equals $\overline{u_{l_1,\dots,l_{n-1},-l_n}}$.</li>
<li><strong>The receptive field convolves in time only.</strong> In space it multiplies and integrates (the neuron sits at one place); that asymmetry is the source of the sign reversal.</li>
<li><strong>"Linearly independent stimuli" must hold frequency by frequency.</strong> For every temporal frequency $l_n$, the $N \times \prod_{i&lt;n}(2L_i+1)$ matrix of the stimuli's space coefficients must have full column rank (card L12.4). With several inputs, $M$ times as many columns (card L12.5).</li>
<li><strong>The integrator starts at 0 at a known time</strong>, so the first interval of a trial is a measurement; otherwise measurements start at the first spike.</li>
<li><strong>For the iPRC:</strong> each perturbation starts on the limit cycle at a spike, is weak, and lasts at most one period $T$ of the stimulus space; time in the formulas is measured from that spike.</li>
<li><strong>Units for the iPRC.</strong> The input $u$ adds to $dV/dt$ (mV/ms, i.e. current over capacitance) and $\varphi^1$ is in ms per mV, so $\int\varphi^1u$ is a time shift.</li>
<li><strong>Noise:</strong> $\varepsilon_k$ i.i.d. Gaussian; the slides give no rule for choosing $\lambda$.</li>
</ul>
<h2>Classification map</h2>
""" + table(["Item", "Tag", "Card"], [
    ["Multidimensional trigonometric space $\\mathcal H_n$; filter space $\\mathbb H_n$; projection $\\mathcal P$", "DEFINITION", "L12.1"],
    ["t-transform of the MultiD [Filter]-[LIF] circuit as $\\langle\\mathcal Ph_n, \\phi_k\\rangle = q_k$ (slide 29 Lemma)", "PROVE", "L12.2"],
    ["Entries of $\\Phi$; sign reversal; ideal-IAF limit (Theorems 26, 27, 29; Remarks 58, 60)", "PROVE", "L12.3"],
    ["Trial and spike counts; spatial CIM (Theorem 28, Remark 61); duality with video decoding (§13.6)", "PROVE", "L12.4"],
    ["Several inputs, ON-OFF pair, self and cross feedback with known kernels (HW6 P1; ch. 8 and 12)", "PROVE", "L12.5"],
    ["Unknown lateral and feedback kernels as extra blocks (§13.5)", "KNOW", "L12.5"],
    ["HH neuron is I/O-equivalent to a reduced PIF neuron for weak inputs; conditional iPRCs for strong ones", "KNOW", "L12.6"],
    ["Spike-time shifts are measurements of $\\mathcal P\\varphi^1$", "PROVE", "L12.6"],
    ["iPRC identification (Theorem 30, eq. 14.6); bandwidth dependence (Remarks 62–64)", "PROVE", "L12.7"],
    ["Receptive fields in cascade with a biophysical spike generator (Theorem 31), with conditional iPRCs", "PROVE", "L12.8"],
    ["CIM as least squares; pseudo-inverse (L13 slides 14–18, Remark 66)", "PROVE", "L13.1"],
    ["Additive Gaussian measurement noise; random thresholds; stochastic conductances", "ASSUMPTION", "L13.2"],
    ["Tikhonov regularization (Theorem 32); Theorems 33–34 for iPRCs and receptive fields", "PROVE / KNOW", "L13.3"],
]) + r"""<h2>Slide problems</h2>
""" + table(["Where", "Problem", "Evidence"], [
    ["L12 slide 52 and book eq. 14.6 (iPRC matrix)", "The $m = -l$ term is printed $u^i_{-l}(t^i_{k+1} - t^i_k)$ inside a bracket multiplied by $1/\\sqrt T$; it should be $u^i_{-l}(t^i_{k+1} - t^i_k)/\\sqrt T$ there, because $\\int e_0 = (t_{k+1}-t_k)/\\sqrt T$. The printed term also has different units from the other terms of the same bracket.", "E1 (SymPy); E4: the printed matrix gives a 63% error, the corrected one 5%. The course's chapter 14 notebook (<code>decode_prc</code>) uses the corrected term."],
    ["L12 slide 35 (counting)", "With $\\nu &lt; 2L_t + 2$ spikes per trial the minimum number of trials is printed $\\lceil\\sum_p(2L_p+1)/(\\nu-1)\\rceil$; it must be the product $\\prod_p(2L_p+1)$, the number of unknowns.", "B5: the product gives 12 trials and identifies; the sum gives 4 trials, rank 12 of 35"],
    ["Book eq. 8.9 vs HW6 figure", "The OFF neuron's t-transform is written with $+\\kappa^2\\delta^2$, while the HW6 figure's OFF threshold is $-\\delta^2$, which gives $-\\kappa^2\\delta^2$. They agree only if $\\delta^2$ is read as a signed threshold. State your convention.", "card L12.5; D1 uses the figure's convention"],
], ) + r"""<p>Smaller points. L12 slide 30 says "greater than" $\prod(2L_p+1) + N$ spikes, slide 33 "greater or equal". L13 slides 16, 18, 23 write the residual norm in $\mathbb R^{n-N}$ although $\Phi$ and $h$ are complex. Slide 24 and the proof of Theorem 32 write the cross term as $2q^H\Phi h$; for complex $h$ it is $2\,\mathrm{Re}(q^H\Phi h)$, which gives the same gradient. Chapter 15's text gives the mean threshold as $\delta = 0.05$; its figure, L13 slide 26 and the course's chapter 15 notebook use 0.005.</p>
<h2>Coverage</h2>
""" + table(["Question", "Source", "Pass 2 prompt"], [
    ["What are multidimensional stimuli and receptive fields; what is identifiable?", "L12 slides 14–19, 24–25", "L12.1"],
    ["Why are spike times measurements of $\\mathcal Ph_n$?", "L12 slides 20–23, 26–29", "L12.2"],
    ["What is $\\Phi$ for a spatiotemporal or spectrotemporal [Filter]-[LIF] circuit?", "L12 slides 30–34", "L12.3"],
    ["How many trials and spikes; why oversampling in time does not help; images", "L12 slides 35, 39–42; book §13.6", "L12.4"],
    ["Several inputs, ON-OFF neurons, lateral connectivity and feedback (HW6 problem 1)", "L12 slides 43–44; book §13.5, ch. 12", "L12.5"],
    ["How does a spike generator measure its own iPRC?", "L12 slides 46–50", "L12.6"],
    ["Identify the iPRC; what bandwidth does to it", "L12 slides 51–58", "L12.7"],
    ["Receptive fields in front of a Hodgkin-Huxley neuron", "L12 slides 59–61", "L12.8"],
    ["Why $h = \\Phi^+q$: the least-squares view", "L13 slides 14–18", "L13.1"],
    ["Noise in the measurements (HW6 problem 2)", "L13 slides 19, 25–26", "L13.2"],
    ["Tikhonov regularization (HW6 problem 2)", "L13 slides 20–24", "L13.3"],
]) + r"""<p><strong>Homework.</strong> HW6 problem 1 is card L12.5 (worked in full, with a simulation, on the practice sheet). HW6 problem 2 uses cards L13.2–L13.3 plus the feedback sum of card L12.5. HW5 (AER and MISO CIMs) is the Lectures 10–11 guide.</p>
<p><strong>Not covered.</strong> L12 slides 1–12 review Lecture 11 (Lectures 10–11 guide). L13 slides 6–12 review Lecture 12 (this guide). L13 slides 27–84 are the course review, mapped at the end of the Lecture 13 tab. The conditional-iPRC family (L12 slide 58) and the stochastic-conductance examples (book §15.2) are described, not derived.</p>
<h2>Not verified</h2>
<ul>
<li><strong>Unknown lateral and feedback kernels (§13.5)</strong> as extra blocks of $\Phi$: not simulated. Known kernels are (D1–D4).</li>
<li><strong>Theorems 33–34</strong> (noise with stochastic conductances): not simulated.</li>
<li><strong>Conditional iPRCs.</strong> Card L12.8 takes them to be the constant-current iPRCs at each interval's operating point (check S1); the book's own construction for strong inputs (eq. 14.3, slide 48) is not reproduced.</li>
<li><strong>The choice of $\lambda$.</strong> G4–G5 pick the best $\lambda$ with knowledge of $\mathcal Ph$ (an oracle sweep). The slides give no practical rule; the course's notebooks use $n\lambda$ with $\lambda = 10^{-11}$, not tested here.</li>
<li><strong>Videos</strong> on L12 slide 40 and L13 slides 12, 75, 81, 83: not viewed.</li>
</ul>
<h2>The one derivation to take to office hours</h2>
<p><strong>Theorem 30 (L12 slides 49–54): which functional does the iPRC matrix use?</strong> The derivation on slide 49 writes each measurement as $\int_0^Tu(s)(\mathcal P\varphi^1)(s - t_k)\,ds$, an integral over the whole period, but the matrix on slides 52–54 integrates $u\,e_l$ over the interspike interval only. That treats $\mathcal P\varphi^1$ as zero between the next spike and $T$, which holds only if $T$ is close to the neuron's period or the bandwidth is high. In simulation (E3) the full-period form, which for a waveform started at the spike gives simply $[\Phi^i]_{kl} = u^i_{-l}$, was more accurate (2.7%) than the interval form (5.4%). Ask which one is intended, and confirm the $1/\sqrt T$ correction to eq. 14.6.</p>
<p class="note"><strong>Partly answered by the course's interactive textbook (chapter 14 notebook).</strong> It uses the interval form, chooses the stimulus period $T$ as the smallest value at or above the neuron's period (<code>select_rkhs</code>), so that $\mathcal P\varphi^1$ has almost nothing to integrate after the next spike, perturbs with waveforms of 2% of the bias every other spike, and uses $N = 4(2M+1)$ waveforms. Its code also confirms the $1/\sqrt T$ correction. What remains for office hours is whether the full-period form $[\Phi^i]_{kl} = u^i_{-l}$ is acceptable when $T$ cannot be matched to the period.</p>
<h2>Sources</h2>
<ul>
<li>Lecture decks 12 and 13; book chapters 12–15 (A. A. Lazar), as provided. Homework 6 handout (problems 1–2); chapter 8 eq. 8.9 for the ON-OFF convention.</li>
</ul>
"""

# =====================================================================================  OPENERS
OPENER = {}
OPENER[12] = r"""<div class="orient">
<h2>Before you start: where Lecture 12 fits</h2>
<p><strong>Where guide 4 left off.</strong> A known stimulus drives an unknown temporal filter in front of a known neuron (IAF, ASDM, AER). Because convolution commutes, identifying the filter is decoding with the roles swapped. With trigonometric stimuli the answer is $h = \Phi^+q$ with $[\Phi]_{kl} = \mathcal L_k(e_l)$; several filters into one neuron (MISO) need several independent trials.</p>
<p><strong>Lecture 12 does two new things.</strong> First, the receptive field becomes a function of several variables (space $x, y$, spectrum $\nu$, and time), as for retinal and cortical cells or auditory spectrotemporal fields. The neuron still produces one current of time, so all the extra dimensions must be explored by changing the stimulus from trial to trial. Second, the spike generator itself becomes the unknown: a Hodgkin-Huxley neuron's iPRC is identified from spike times, using the PIF model of Lecture 4.</p>
{FIG:g5-circuit-md|The circuit of the first half. A stimulus of $n$ variables passes through a receptive field that convolves in time and integrates over the other variables. The resulting current $v(t)$ drives a leaky IAF neuron. The stimulus is known; the receptive field is the unknown.}
<ul>
<li><strong>Card L12.1</strong>: the stimulus space in $n$ dimensions and what a receptive field projects onto.</li>
<li><strong>Card L12.2</strong>: each interspike interval measures the projection of the receptive field.</li>
<li><strong>Card L12.3</strong>: the measurement matrix, and why the space indices change sign.</li>
<li><strong>Card L12.4</strong>: how many trials and spikes, and why a long recording of one stimulus is not enough.</li>
<li><strong>Card L12.5</strong>: several inputs, ON-OFF neurons, lateral connections and feedback (HW6 problem 1).</li>
<li><strong>Card L12.6</strong>: why spike-time shifts measure a neuron's iPRC.</li>
<li><strong>Card L12.7</strong>: identifying the iPRC, and what the stimulus bandwidth does to the answer.</li>
<li><strong>Card L12.8</strong>: receptive fields in front of a Hodgkin-Huxley neuron.</li>
</ul>
<p><strong>The maths you need.</strong> Guide 4's trigonometric space, its Dirichlet kernel and $\Phi$; the Riesz representation theorem (a bounded linear functional is an inner product with some fixed element); the LIF t-transform; guide 1's PRC, iPRC and PIF neuron.</p>
</div>
<p>Lecture 12 keeps the identification machine of Lectures 10–11 and asks two questions: what changes when the receptive field has more dimensions than the neuron's output, and can the neuron's own dynamics be identified the same way?</p>
"""
OPENER_TERMS = [
    ("Receptive field", "The part of the stimulus space that drives a neuron, modelled as a kernel over all stimulus variables (space, spectrum, time).", "L12 opener"),
    ("Riesz representation theorem", "Every bounded linear functional $\\mathcal L$ on a Hilbert space is an inner product with a fixed element: $\\mathcal L(w) = \\langle w, \\phi\\rangle$.", "L12 opener"),
    ("Least squares", "Choosing the unknown that makes the predicted measurements closest, in sum of squares, to the recorded ones.", "L13 opener"),
]
OPENER[13] = r"""<div class="orient">
<h2>Before you start: where Lecture 13 fits</h2>
<p><strong>Where Lecture 12 left off.</strong> Every identification problem so far ended in $\Phi h = q$, solved by $h = \Phi^+q$, and every check assumed the spike times were exact.</p>
<p><strong>Lecture 13</strong> first shows that $h = \Phi^+q$ is the least-squares fit of the measurements, then adds noise to them. With noise no method recovers $\mathcal Ph$ exactly, and least squares fits the noise too. Tikhonov regularization adds a penalty on the size of the estimate and is still one linear solve. The same formula serves the iPRC and the receptive fields of Lecture 12 when the neuron has stochastic ion channels (book §15.2). Slides 27–84 review the whole course; the table at the end of this tab says where each part is in guides 1–4.</p>
{FIG:g5-noise|An ideal IAF integrator with a random threshold. Each spike fires at a slightly different level $\delta_k$ (dots) around the mean $\delta$ (dashed). The t-transform still holds, but its right-hand side is off by $C(\delta_k - \delta)$ each time.}
<ul>
<li><strong>Card L13.1</strong>: the identification machine as least squares.</li>
<li><strong>Card L13.2</strong>: how noise enters the measurements.</li>
<li><strong>Card L13.3</strong>: Tikhonov regularization and its closed form.</li>
</ul>
<p><strong>The maths you need.</strong> Lecture 7's least squares and pseudo-inverse (guide 2, card L7.4); the gradient of a quadratic form; conjugate transpose $A^H$.</p>
</div>
"""

# =====================================================================================  CARDS
CARDS = []

CARDS.append(dict(lec=12, cid="L12.1", title="Multidimensional stimuli, receptive fields and their projection", tag="DEFINITION",
    meta="L12 slides 14–19, 24–25 · book §13.1, Definitions 35–37, Examples 21–22",
    question="What are the stimuli and the receptive fields of a multidimensional circuit, and what part of a receptive field can an experiment reach?",
    idea="A stimulus of $n$ variables is a finite sum of $n$-dimensional complex exponentials, with its own order $L_i$ and bandwidth $\\Omega_i$ in each variable; the last variable is time. The space has dimension $\\prod_i(2L_i+1)$, so it is just a long coefficient vector. A receptive field is any kernel with finite support, but the stimuli only ever touch its projection onto this space, $\\mathcal Ph_n$: that is what is identified, and it approaches $h_n$ as the bandwidths grow.",
    figs=[("g5-space", "Two elements of $\\mathcal H_2$ (space $x$, time $t$) with $L_1 = 2$, $\\Omega_1 = 2\\pi\\cdot2$ (period 1) and $L_2 = 3$, $\\Omega_2 = 2\\pi\\cdot20$ rad/s (period 150 ms). a: one basis function plus its conjugate, a plane wave drifting in space-time. b: a random real stimulus, a sum of all $5\\times7 = 35$ such terms. Solid contours positive, dashed negative.")],
    words=[("Multidimensional trigonometric space $\\mathcal H_n$", "Functions $u_n = \\sum_{\\mathbf l}u_{\\mathbf l}e_{\\mathbf l}$ on the box $\\mathbb D_n = [0,T_1]\\times\\dots\\times[0,T_n]$, with one order $L_i$ and bandwidth $\\Omega_i$ per variable. Dimension $\\prod_i(2L_i+1)$."),
           ("Period $T_i$", "$T_i = 2\\pi L_i/\\Omega_i$: the stimulus repeats with this period in variable $i$; spectral lines are $1/T_i$ apart."),
           ("Multi-index $\\mathbf l$", "$\\mathbf l = (l_1, \\dots, l_n)$ with $|l_i| \\le L_i$; it labels one basis function and one coefficient."),
           ("Spectrotemporal receptive field (STRF)", "A kernel $h_2(\\nu, t)$ over frequency band and time: an auditory neuron's preference."),
           ("Spatiotemporal receptive field", "A kernel $h_3(x, y, t)$ over image position and time: a visual neuron's preference."),
           ("Filter space $\\mathbb H_n$", "Kernels in $L^1$ supported in $\\mathbb D_n$: finite memory in time, finite extent in space, causal in time, BIBO stable."),
           ("Projection $\\mathcal Ph_n$", "$\\sum_{\\mathbf l}h_{\\mathbf l}e_{\\mathbf l}$ with $h_{\\mathbf l} = \\langle h_n, e_{\\mathbf l}\\rangle$: the part of the kernel the stimuli can see.")],
    body=r"""<p><strong>Needs first.</strong> Guide 4 card L11.1 (one-dimensional trigonometric space and Dirichlet kernel).</p>
<p><strong>Formal statement.</strong></p>
""" + disp(r"u_n(x_1,\dots,x_n) = \sum_{l_1=-L_1}^{L_1}\cdots\sum_{l_n=-L_n}^{L_n}u_{l_1\dots l_n}\,e_{l_1\dots l_n}(x_1,\dots,x_n),\qquad e_{l_1\dots l_n} = \frac{1}{\sqrt{T_1\cdots T_n}}\exp\Big(\sum_{i=1}^n\frac{jl_i\Omega_ix_i}{L_i}\Big)") + r"""<p>with $\langle u, w\rangle = \int_{\mathbb D_n}u\,\bar w$. The $e_{\mathbf l}$ are orthonormal, and $\mathcal H_n$ is an RKHS with kernel $K_n(\mathbf y;\mathbf x) = \sum_{\mathbf l}e_{\mathbf l}(\mathbf y)\overline{e_{\mathbf l}(\mathbf x)}$, a product of one-dimensional Dirichlet kernels. The filter space is $\mathbb H_n = \{h_n \in L^1(\mathbb R^n) : \operatorname{supp}h_n \subseteq \mathbb D_n\}$, which needs $L_i \ge S_i\Omega_i/2\pi$ for a kernel of extent $S_i$. The projection is</p>
""" + disp(r"(\mathcal Ph_n)(\mathbf x) = \langle h_n, K_n(\cdot\,;\mathbf x)\rangle = \sum_{\mathbf l}h_{\mathbf l}\,e_{\mathbf l}(\mathbf x),\qquad h_{\mathbf l} = \langle h_n, e_{\mathbf l}\rangle .") + r"""<p><strong>Real stimuli.</strong> $u_n$ is real exactly when $u_{-\mathbf l} = \overline{u_{\mathbf l}}$ for every $\mathbf l$ (all indices negated together).</p>
<p><strong>Check.</strong> Dimensions of the book's examples: spectrotemporal $L_1 = 16$, $L_2 = 24$: $33\times49 = 1617$; video $L_1 = L_2 = 9$, $L_3 = 5$: $19\times19\times11 = 3971$; images $L_1 = L_2 = 12$: $25\times25 = 625$. These are the numbers of unknowns of cards L12.3–L12.4.</p>
<p><strong>If an assumption is dropped.</strong> If the kernel is longer than the period in some variable ($S_i &gt; T_i$), the periodic projection folds it onto itself and $\mathcal Ph_n$ no longer resembles $h_n$ on its support.</p>
"""))

CARDS.append(dict(lec=12, cid="L12.2", title="Each interspike interval measures the projection of the receptive field", tag="PROVE",
    meta="L12 slides 20–23, 26–29 (Lemma on slide 29) · book §13.2, eqs 13.3–13.6, 13.18–13.19 · check B1",
    question="Why is each interspike interval of a multidimensional [Filter]-[LIF] circuit a linear measurement of $\\mathcal Ph_n$?",
    idea="The receptive field collapses every variable except time: its output $v(t)$ is a current. The LIF neuron turns each interval between spikes into a number $q_k$ that depends only on spike times and known parameters. Because the stimulus lies in $\\mathcal H_n$, the kernel can be replaced by its projection without changing $v$, so $q_k$ is a linear function of $\\mathcal Ph_n$, and by Riesz an inner product with some $\\phi_k$.",
    figs=[("g5-vt", "One trial of the simulated spatiotemporal circuit (check B1). The receptive field's output current $v(t)$ over one 150 ms period, and the 31 spikes of a leaky IAF neuron ($RC = 50$ ms, $C = 1$, $b = 1$, $\\delta = 0.004$). Each interval between consecutive spikes gives one number $q_k$.")],
    words=[("Receptive-field output $v(t)$", "$\\int_{\\mathbb D_n}h_n(x_1,\\dots,x_{n-1},s)\\,u_n(x_1,\\dots,x_{n-1},t-s)\\,dx\\,ds$: convolution in time, integration over the other variables."),
           ("Leaky IAF t-transform", "$\\int_{t_k}^{t_{k+1}}(b + v)\\,e^{(t-t_{k+1})/RC}dt = C\\delta$, after reset to 0 at $t_k$."),
           ("Measurement functional $\\mathcal L_k$", "The linear map from a candidate kernel to the number the $k$-th interval would report."),
           ("Conditional I/O equivalence", "For stimuli in $\\mathcal H_n$, the circuits with $h_n$ and with $\\mathcal Ph_n$ produce identical spikes; only $\\mathcal Ph_n$ can be identified.")],
    body=r"""<p><strong>Needs first.</strong> Guide 4 cards L10.3–L10.4 (the one-dimensional case); the LIF t-transform (crib sheet §1).</p>
<p><strong>Formal statement (Lemma, slide 29).</strong> For $u_n \in \mathcal H_n$, $h_n \in \mathbb H_n$ and a leaky IAF neuron (resistance $R$, capacitance $C$, threshold $\delta$, bias $b$, reset to 0),</p>
""" + disp(r"\int_{t_k}^{t_{k+1}}v(t)\,e^{(t-t_{k+1})/RC}dt = q_k = C\delta + bRC\big[e^{-(t_{k+1}-t_k)/RC}-1\big],\qquad q_k = \mathcal L_k(\mathcal Ph_n) = \langle\mathcal Ph_n, \phi_k\rangle,\ \ \phi_k\in\mathcal H_n,") + r"""<p>with $\mathcal L_k(w) = \int_{t_k}^{t_{k+1}}\Big[\int_{\mathbb D_n}u_n(\mathbf x', s)\,w(\mathbf x', t - s)\,d\mathbf x'\,ds\Big]e^{(t-t_{k+1})/RC}dt$, where $\mathbf x' = (x_1,\dots,x_{n-1})$.</p>
""" + deriv([
    ("$C\\,dV/dt = -V/R + b + v(t)$, $V(t_k^+) = 0$, $V(t_{k+1}) = \\delta$", "definition (leaky IAF, reset to 0)"),
    ("$\\delta = \\frac1C\\int_{t_k}^{t_{k+1}}\\big(b + v(t)\\big)e^{(t-t_{k+1})/RC}dt$", "calculus (integrating factor $e^{t/RC}$)"),
    ("$\\frac bC\\int_{t_k}^{t_{k+1}}e^{(t-t_{k+1})/RC}dt = bR\\big(1 - e^{-(t_{k+1}-t_k)/RC}\\big)$, so $\\int v\\,e^{(t-t_{k+1})/RC} = C\\delta + bRC\\big[e^{-(t_{k+1}-t_k)/RC} - 1\\big] = q_k$", "algebra"),
    ("$u_n(\\mathbf x', t - s) = \\int_{\\mathbb D_n}u_n(\\mathbf y)\\,K_n(\\mathbf y;\\mathbf x', t - s)\\,d\\mathbf y$", "reproducing property ($u_n \\in \\mathcal H_n$, $K_n$ real)"),
    ("$v(t) = \\int_{\\mathbb D_n}u_n(\\mathbf y)\\Big[\\int h_n(\\mathbf x', s)K_n(\\mathbf x', s;\\mathbf y', t - y_n)\\,d\\mathbf x'ds\\Big]d\\mathbf y = \\int_{\\mathbb D_n}u_n(\\mathbf y)(\\mathcal Ph_n)(\\mathbf y', t - y_n)\\,d\\mathbf y$", "Fubini; $K_n$ is a real, even function of the coordinate differences; definition of $\\mathcal P$ (card L12.1)"),
    ("So $h_n$ and $\\mathcal Ph_n$ give the same $v$, the same spikes, the same $q_k$: $q_k = \\mathcal L_k(\\mathcal Ph_n)$", "steps 3 and 5 (conditional I/O equivalence)"),
    ("$\\mathcal L_k$ is linear and bounded on the finite-dimensional $\\mathcal H_n$, so $\\mathcal L_k(w) = \\langle w, \\phi_k\\rangle$ for one $\\phi_k \\in \\mathcal H_n$", "Riesz representation theorem"),
]) + r"""<p><strong>The three cases on the slides.</strong> Spectrotemporal ($n = 2$, $u_2(\nu, t)$, eq. 13.3), spatiotemporal ($n = 3$, $u_3(x, y, t)$, eq. 13.5) and spatial ($v(t) = \int h_2(x,y)\,u_3(x,y,t)\,dx\,dy$, eq. 13.6): same steps.</p>
<p><strong>Check.</strong> B1: five trials of the simulated $n = 2$ circuit, $q_k$ computed from spike times only, identify $\mathcal Ph$ to $5\times10^{-6}$.</p>
<p><strong>If an assumption is dropped.</strong> If $u_n \notin \mathcal H_n$ (not periodic or not bandlimited in some variable), step 4 fails: $v$ then depends on parts of $h_n$ outside the projection, and $q_k$ is not a function of $\mathcal Ph_n$ alone.</p>
"""))

CARDS.append(dict(lec=12, cid="L12.3", title="The measurement matrix, and why space indices change sign", tag="PROVE",
    meta="L12 slides 30–34, 37–38 · book Theorems 26, 27, 29, eqs 13.7–13.14, 13.17, 13.20, Remarks 58, 60 · checks A1–A4, B1–B2",
    question="What are the entries of $\\Phi$ for a multidimensional [Filter]-[LIF] circuit, and where does $u_{-l_1,\\dots,-l_{n-1},l_n}$ come from?",
    idea="Feed the measurement functional each basis function: $[\\Phi]_{kl} = \\mathcal L_k(e_{\\mathbf l})$, the crib sheet's bold line. In time the receptive field convolves, which keeps the frequency index. In space it only multiplies kernel and stimulus and integrates, with no complex conjugate, and $\\int e_{l}(x)e_m(x)dx$ picks out $m = -l$. So the stimulus coefficient that multiplies $h_{\\mathbf l}$ has its space indices negated and its time index unchanged.",
    figs=[("g5-rf", "Identifying a drifting receptive field $h(x, t)$ (check B1). a: the true kernel. b: its projection onto the 35-dimensional space, which is all an experiment can reach. c: the projection identified from five trials, error $5\\times10^{-6}$. d: the same data with the sign reversal left out ($u_{l_1, l_2}$ in place of $u_{-l_1, l_2}$): error 99%, a different field.")],
    words=[("Measurement matrix $\\Phi$", "Rows: one per interspike interval (stacked over trials). Columns: one per basis function $e_{\\mathbf l}$. Entry: what that interval would report if the kernel were $e_{\\mathbf l}$."),
           ("Sign reversal", "The column for $h_{l_1\\dots l_n}$ carries the stimulus coefficient $u_{-l_1,\\dots,-l_{n-1},l_n}$: space indices flipped, time index kept."),
           ("Ideal-IAF limit", "$R \\to \\infty$: the exponential weight disappears and the entries become plain integrals of $e_{l_n}$ over the interval."),
           ("Pseudo-inverse $\\Phi^+$", "Gives the least-squares solution of smallest norm (card L13.1).")],
    body=r"""<p><strong>Needs first.</strong> Card L12.2; guide 4 card L11.2 (the one-dimensional entries).</p>
<p><strong>Formal statement (Theorem 29).</strong> Let $u_n^1, \dots, u_n^N \in \mathcal H_n$ be linearly independent. If $N \ge \prod_{i=1}^{n-1}(2L_i+1)$ and each trial produces at least $2L_n + 2$ spikes, then $\mathcal Ph_n = \sum_{\mathbf l}h_{\mathbf l}e_{\mathbf l}$ with $h = \Phi^+q$, $\Phi = [\Phi^1;\dots;\Phi^N]$, $q = [q^1;\dots;q^N]$ and</p>
""" + disp(r"[\Phi^i]_{k\mathbf l} = \frac{RC\,L_n\sqrt{T_n}\;u^i_{-l_1,\dots,-l_{n-1},l_n}}{jl_n\Omega_nRC + L_n}\Big[e_{l_n}(t^i_{k+1}) - e_{l_n}(t^i_k)\,e^{(t^i_k - t^i_{k+1})/RC}\Big].") + r"""<p>Ideal IAF ($R\to\infty$; book Remarks 58, 60), with $q^i_k = C\delta - b(t^i_{k+1} - t^i_k)$:</p>
""" + disp(r"[\Phi^i]_{k\mathbf l} = \begin{cases}u^i_{-l_1,\dots,-l_{n-1},l_n}\,(t^i_{k+1} - t^i_k), & l_n = 0\\[4pt] u^i_{-l_1,\dots,-l_{n-1},l_n}\,\dfrac{L_n\sqrt{T_n}\big(e_{l_n}(t^i_{k+1}) - e_{l_n}(t^i_k)\big)}{jl_n\Omega_n}, & l_n\ne0.\end{cases}") + deriv([
    ("$\\mathcal Ph_n = \\sum_{\\mathbf l}h_{\\mathbf l}e_{\\mathbf l}$, so $q^i_k = \\mathcal L^i_k(\\mathcal Ph_n) = \\sum_{\\mathbf l}h_{\\mathbf l}\\,\\mathcal L^i_k(e_{\\mathbf l})$: $q^i = \\Phi^ih$ with $[\\Phi^i]_{k\\mathbf l} = \\mathcal L^i_k(e_{\\mathbf l})$", "card L12.2; linearity"),
    ("$\\mathcal L^i_k(e_{\\mathbf l}) = \\int_{t_k}^{t_{k+1}}\\Big[\\int_{\\mathbb D_n}e_{\\mathbf l}(\\mathbf x', t - s)\\,u^i(\\mathbf x', s)\\,d\\mathbf x'ds\\Big]e^{(t-t_{k+1})/RC}dt$, with $u^i = \\sum_{\\mathbf m}u^i_{\\mathbf m}e_{\\mathbf m}$", "definition of $\\mathcal L_k$; expansion of the stimulus"),
    ("Space: $\\int_0^{T_i}e_{l_i}(x)\\,e_{m_i}(x)\\,dx = 1$ if $m_i = -l_i$, else 0", "orthonormality, with $e_{m} = \\overline{e_{-m}}$ (no conjugate in the integral); check A1"),
    ("Time: $\\int_0^{T_n}e_{l_n}(t - s)\\,e_{m_n}(s)\\,ds = \\sqrt{T_n}\\,e_{l_n}(t)$ if $m_n = l_n$, else 0", "$e_l(t-s) = \\sqrt{T_n}\\,e_l(t)\\overline{e_l(s)}$; orthonormality; check A2"),
    ("Inner bracket $= \\sqrt{T_n}\\,u^i_{-l_1,\\dots,-l_{n-1},l_n}\\,e_{l_n}(t)$", "steps 3–4"),
    ("$\\sqrt{T_n}\\int_{t_k}^{t_{k+1}}e_{l_n}(t)e^{(t - t_{k+1})/RC}dt = \\dfrac{RC\\,L_n\\sqrt{T_n}}{jl_n\\Omega_nRC + L_n}\\big[e_{l_n}(t_{k+1}) - e_{l_n}(t_k)e^{(t_k - t_{k+1})/RC}\\big]$", "calculus; check A3"),
    ("Let $R\\to\\infty$: the ideal-IAF entries", "limit; check A4"),
    ("Stack the trials; $h = \\Phi^+q$ when $r(\\Phi) = \\prod_{i=1}^n(2L_i+1)$", "card L13.1"),
]) + r"""<p><strong>Reading the crib sheet's line.</strong> "Integrating $u^i$ against $e_{l_1\dots l_n}$ conjugates the non-temporal dimensions": for a real stimulus $u_{-l_1,\dots,-l_{n-1},l_n} = \overline{u_{l_1,\dots,l_{n-1},-l_n}}$, so negating the space indices is the same as conjugating and negating the time index.</p>
<p><strong>Independent confirmation.</strong> The course's chapter 13 notebook computes a video receptive field's output as $\sqrt{T_t}\sum_{m_t}\big[\sum_{m_x,m_y}h_{m_x,m_y,m_t}\,u_{-m_x,-m_y,m_t}\big]e_{m_t}(t)$: the same reversal.</p>
<p><strong>Spatial CIM (Theorem 28).</strong> For a still image the kernel has no time variable, both indices flip, and $[\Phi^i]_{k\mathbf l} = u^i_{-l_1,-l_2}(t^i_{k+1} - t^i_k)$ (card L12.4).</p>
<p><strong>Check.</strong> A1–A4 (SymPy). B1: identification error $5\times10^{-6}$. B2: without the sign reversal, error 0.99.</p>
<p><strong>If an assumption is dropped.</strong> Writing $u_{l_1,\dots,l_n}$ (no reversal) fits the wrong coefficients (B2, picture d). If the kernel also convolved in space, the space index would not flip, but then the output would depend on position, not only on time.</p>
"""))

CARDS.append(dict(lec=12, cid="L12.4", title="How many trials and spikes: why one long recording is not enough", tag="PROVE",
    meta="L12 slides 30, 33, 35, 39–42 · book Theorems 26–29, Remarks 57, 59, 61, §13.6 · checks B3–B5, C1–C2, V1–V3",
    question="How many stimuli and spikes identify an $n$-dimensional receptive field, and why can't a neuron that fires fast enough identify it from one stimulus?",
    idea="In one trial the receptive field's output is a temporal trigonometric polynomial with only $2L_n+1$ coefficients. However fast the neuron fires, it measures those coefficients and nothing else, so one trial is worth at most $2L_n+1$ measurements. The remaining dimensions have to come from different stimuli. A still image is the extreme case: its output is constant, worth one measurement.",
    figs=[("g5-rank", "Rank of $\\Phi$ in the simulated circuit ($L_1 = 2$ in space, $L_2 = 3$ in time; 35 unknowns). a: each trial (30 or more spikes) adds exactly $2L_2 + 1 = 7$ to the rank, so five trials are needed. b: within one trial the rank stops at 7, however many measurements are used."),
          ("g5-spatial", "Spatial CIM (Theorem 28) with still images, $L_1 = L_2 = 2$ (25 unknowns). Each image gives one useful measurement, so 25 images identify the projection (error $7\\times10^{-13}$); 24 do not (rank 24).")],
    words=[("Informative measurement", "A measurement that adds to the rank of $\\Phi$. Per trial there are at most $2L_n+1$."),
           ("Trials $N$", "Separate stimuli (I/O pairs). They play the role that neurons play in a decoding population."),
           ("$\\nu$", "Spikes per trial; they give $\\nu - 1$ measurements because each uses two consecutive spikes."),
           ("Spatial CIM", "Identifying $h_2(x, y)$ from still images; the output is constant during each image."),
           ("Duality (trials and neurons)", "Identifying a kernel with $N$ trials is decoding a stimulus with $N$ neurons, with the stimulus playing the filter's role.")],
    body=r"""<p><strong>Needs first.</strong> Card L12.3.</p>
<p><strong>Formal statement.</strong> There are $\prod_{i=1}^n(2L_i+1)$ unknowns. One trial gives rank at most $2L_n+1$. If every trial yields $\nu \ge 2L_n+2$ spikes, the minimum is</p>
""" + disp(r"N \ge \prod_{i=1}^{n-1}(2L_i+1)\quad\text{trials};\qquad\text{if }\nu &lt; 2L_n+2:\quad N \ge \Big\lceil\frac{\prod_{i=1}^{n}(2L_i+1)}{\nu - 1}\Big\rceil,") + r"""<p>and in all cases the total number of spikes is at least $\prod_i(2L_i+1) + N$. Slide 35 prints the second bound with a sum $\sum_p(2L_p+1)$; it must be the product (B5). For images (Theorem 28) the output is constant, so $N \ge (2L_1+1)(2L_2+1)$ images with at least 2 spikes each.</p>
""" + deriv([
    ("$v^i(t) = \\sqrt{T_n}\\sum_{\\mathbf l}h_{\\mathbf l}\\,u^i_{-l_1,\\dots,-l_{n-1},l_n}e_{l_n}(t) = \\sum_{l_n}v^i_{l_n}e_{l_n}(t)$", "card L12.3, step 5"),
    ("Every row of $\\Phi^i$ is $\\sum_{l_n}c_k(l_n)\\,a^i_{l_n}$, where $a^i_{l_n}$ is the vector with entries $\\sqrt{T_n}u^i_{-\\mathbf l', l_n}$ in the columns with that $l_n$; so $r(\\Phi^i) \\le 2L_n+1$", "algebra (rows are combinations of $2L_n+1$ fixed vectors)"),
    ("Fix $l_n$: the $N$ trials give $N$ equations $v^i_{l_n} = \\sqrt{T_n}\\sum_{\\mathbf l'}h_{\\mathbf l', l_n}u^i_{-\\mathbf l', l_n}$ in $\\prod_{i&lt;n}(2L_i+1)$ unknowns, so $N \\ge \\prod_{i&lt;n}(2L_i+1)$", "counting, frequency by frequency"),
    ("Each trial must supply $2L_n+1$ measurements, i.e. $2L_n+2$ spikes", "one measurement per interval between consecutive spikes"),
    ("With $\\nu$ spikes per trial, $N(\\nu - 1) \\ge \\prod_{i=1}^n(2L_i+1)$", "counting"),
    ("Still image: $v^i$ is constant, only $l_n = 0$ survives, so one measurement per image", "Remark 61"),
]) + r"""<p><strong>Duality (book §13.6).</strong> To decode an $n$-dimensional stimulus, a population needs $N \ge \prod_{i&lt;n}(2L_i+1)$ neurons, each giving at least $2L_n+1$ measurements. This is a sufficient condition for video decoding; earlier chapters gave only the necessary one (enough spikes in total).</p>
<p><strong>A full video receptive field</strong> (after the course's chapter 13 notebook). With $x$, $y$ and $t$ the count is the same: $L_1 = L_2 = 2$ and $L_3 = 3$ give $5\times5\times7 = 175$ unknowns, one video gives rank $2L_3 + 1 = 7$, and $(2L_1+1)(2L_2+1) = 25$ videos are needed.</p>
{FIG:g5-video|A receptive field over $x$, $y$ and $t$ (a Gabor that drifts and rotates), shown as slices at 10, 30 and 50 ms. Top: its projection. Middle: identified from 25 videos (checks V1–V2, error $2\times10^{-4}$). Bottom: the same data decoded without the sign reversal, $u_{l_1,l_2,l_3}$ in place of $u_{-l_1,-l_2,l_3}$: the field comes out mirrored (check V3, error 114%).}
<p><strong>Check.</strong> B3: four trials (one short), many spikes: rank 28 of 35, error 0.47. B4: one trial, 31 measurements, rank 7. B5: $\nu = 4$: the product bound gives 12 trials and identifies; the printed sum gives 4 trials and rank 12. C1–C2: 25 images identify, 24 give rank 24 although they produce 120 intervals. V1–V3 (video): 25 videos identify all 175 coefficients to $2\times10^{-4}$; 24 give rank 168 (error 20%); one video gives rank 7; without the sign reversal the field comes out mirrored (error 114%).</p>
<p><strong>If an assumption is dropped.</strong> If two trials share a spatial pattern at some temporal frequency, the per-frequency system of step 3 loses an equation and the rank stays short, however many spikes are recorded.</p>
"""))

CARDS.append(dict(lec=12, cid="L12.5", title="Several inputs, ON-OFF neurons, lateral connections and feedback", tag="PROVE",
    meta="L12 slides 43–44 · book §13.5, Fig. 13.13; ch. 12 Theorems 24–25, Remarks 54–55; ch. 8 eq. 8.9 · HW6 problem 1 · checks D1–D4",
    question="How do the t-transform and $\\Phi$ change when several receptive fields feed an ON-OFF pair of neurons that feed their spikes back to themselves and to each other?",
    idea="Feedback and lateral inputs are driven by spikes, and all spikes are observed. With known kernels those terms are numbers, and they move into $q$; with unknown kernels they become extra unknowns, extra columns of $\\Phi$. Several inputs add a block of columns each. Two neurons that sample the same current add rows but not rank: together they help reach $2L_n+1$ measurements per trial, but they cannot replace trials.",
    figs=[("g5-circuit-onoff", "The HW6 problem 1 circuit. Two spatiotemporal receptive fields are summed into $v$, which drives an ON neuron (threshold $+\\delta^1$) and an OFF neuron (threshold $-\\delta^2$). $h^{11}$ and $h^{22}$ are self-feedback, $h^{12}$ (driven by neuron 1) and $h^{21}$ (driven by neuron 2) are cross-feedback. At the OFF neuron both feedback inputs are subtracted."),
          ("g5-onoff", "Simulation of that circuit (checks D1–D4) with $L_1 = 2$ in space and $L_2 = 3$ in time per input. a: one trial, its current $v$ and both spike trains. b: the rank of $\\Phi$ rises by 7 per trial, both neurons together, up to the 70 unknowns at $N = M(2L_1+1) = 10$ trials.")],
    words=[("ON / OFF neuron", "An IAF neuron that fires when its integral reaches $+\\delta$ (ON) or $-\\delta$ (OFF)."),
           ("Self feedback", "A neuron's own spikes filtered by $h^{jj}$ and added (or subtracted) at its own input."),
           ("Cross (lateral) feedback", "Neuron $i$'s spikes filtered by $h^{ij}$ and fed to neuron $j$."),
           ("Summation range", "Which past spikes contribute over $[t_k, t_{k+1}]$: own spikes $l \\le k$; the other neuron's spikes with $t_l &lt; t_{k+1}$, from $\\max(t_k, t_l)$ on."),
           ("Block of unknowns", "The coefficients of one unknown kernel: one block of columns of $\\Phi$."),
           ("MISO", "Multiple inputs, single output: several receptive fields summed into one current.")],
    body=r"""<p><strong>Needs first.</strong> Cards L12.3–L12.4; guide 2 cards L7.6–L7.7 (feedback, ON-OFF); guide 4 cards L11.5–L11.6 (MISO, spike-train inputs).</p>
<p><strong>Formal statement (known feedback kernels).</strong> Ideal IAF neurons, reset to 0; signs as in the figure. With $v(t) = \sum_{m=1}^M\int_{\mathbb D}h^m(\mathbf x, s)\,u^m(\mathbf x, t - s)\,d\mathbf x\,ds$,</p>
""" + disp(r"\int_{t^1_k}^{t^1_{k+1}}\!v\,ds = \kappa^1\delta^1 - b^1(t^1_{k+1}-t^1_k) - \sum_{l\le k}\int_{t^1_k}^{t^1_{k+1}}\!h^{11}(s - t^1_l)\,ds - \sum_l\int_{t^1_k}^{t^1_{k+1}}\!h^{21}(s - t^2_l)\,ds\,\mathbb 1_{\{t^2_l&lt;t^1_{k+1}\}} = q^1_k") + disp(r"\int_{t^2_k}^{t^2_{k+1}}\!v\,ds = -\kappa^2\delta^2 - b^2(t^2_{k+1}-t^2_k) + \sum_{l\le k}\int_{t^2_k}^{t^2_{k+1}}\!h^{22}(s - t^2_l)\,ds + \sum_l\int_{t^2_k}^{t^2_{k+1}}\!h^{12}(s - t^1_l)\,ds\,\mathbb 1_{\{t^1_l&lt;t^2_{k+1}\}} = q^2_k") + r"""<p>(for the OFF neuron $b^2 &lt; 0$, so that its integral runs down to $-\delta^2$). Then $q^{ij}_k = \sum_m\langle\mathcal Ph^m, \phi^{ijm}_k\rangle$ for trial $i$, neuron $j$, and</p>
""" + disp(r"[\Phi^{ij}]_{k,(m,\mathbf l)} = u^{im}_{-l_1,\dots,-l_{n-1},l_n}\times\begin{cases}t^{ij}_{k+1} - t^{ij}_k, & l_n = 0\\ L_n\sqrt{T_n}\big(e_{l_n}(t^{ij}_{k+1}) - e_{l_n}(t^{ij}_k)\big)/(jl_n\Omega_n), & l_n \ne 0\end{cases}") + r"""<p>Rows are stacked over trials and neurons, columns are one block per input, $h = [h^1; \dots; h^M]$ (the order of Theorem 25; Theorem 24 interleaves the inputs inside each frequency, $\Phi = \operatorname{diag}(\Phi^1,\dots,\Phi^N)[U^1;\dots;U^N]$, which is the same matrix with its columns permuted). Identification needs $r(\Phi) = M\prod_i(2L_i+1)$, hence $N \ge M\prod_{i&lt;n}(2L_i+1)$ trials, at least $2L_n+1$ measurements per trial from the two neurons together, and for every frequency the $N\times M\prod_{i&lt;n}(2L_i+1)$ matrix of stimulus coefficients of full column rank (Remark 54, generalized).</p>
""" + deriv([
    ("Neuron 1: the integrator starts at 0 at $t^1_k$ and reaches $\\delta^1$ at $t^1_{k+1}$: $\\frac1{\\kappa^1}\\int\\big[b^1 + v + \\sum h^{11}(s - t^1_l) + \\sum h^{21}(s - t^2_l)\\big]ds = \\delta^1$", "definition; signs read at the summing junction"),
    ("Causal kernels: $h(s - t_l) = 0$ for $s &lt; t_l$. Neuron 1 fires no spike inside its own interval, so its own spikes are $l \\le k$. Neuron 2 may fire inside it: indicator $t^2_l &lt; t^1_{k+1}$, and that spike contributes only over $[t^2_l, t^1_{k+1}]$", "causality; crib sheet §3 summation ranges"),
    ("Move everything computable from spike times and known kernels to the right: $q^1_k$", "algebra; spikes observed, kernels known"),
    ("Neuron 2 reaches $-\\delta^2$ and its two feedback inputs are subtracted: $q^2_k$ with the signs shown", "same steps"),
    ("$v = \\sum_m v^m$ and $\\int_{t_k}^{t_{k+1}}v^m = \\sum_{\\mathbf l}h^m_{\\mathbf l}\\big[\\sqrt{T_n}u^m_{-\\mathbf l', l_n}\\int_{t_k}^{t_{k+1}}e_{l_n}\\big]$", "card L12.3, steps 3–5, for each input"),
    ("Stack rows over neurons and trials; one column block per input", "linearity; Theorems 24–25"),
    ("Per trial both neurons measure the same $v^i$, so $r \\le 2L_n+1$; per frequency $N$ equations in $M\\prod_{i&lt;n}(2L_i+1)$ unknowns", "card L12.4; Remark 54"),
]) + r"""<p><strong>Unknown lateral and feedback kernels (§13.5; KNOW).</strong> Replace each observed spike train by its projection $\mathcal Ps^j = \mathbb 1_{[0,T]}s^j * K(\cdot, 0)$ (each spike becomes a reproducing kernel, as in guide 4 card L11.6). The kernels' coefficients become extra unknowns, with columns $\pm\sqrt{T_n}\,s^j_{l}\int_{t_k}^{t_{k+1}}e_{l}$, $s^j_l = \sum_{t^j_m\in[0,T]}\overline{e_l(t^j_m)}$, built exactly like a temporal stimulus. The approximation holds once the window is past the kernels' memory. The book's example identifies both receptive fields and the four temporal kernels to between −26 and −34 dB.</p>
<p><strong>The OFF neuron's sign.</strong> Book eq. 8.9 writes $+\kappa^2\delta^2$; reading the threshold $-\delta^2$ off the HW6 figure gives $-\kappa^2\delta^2$ as above. They agree if $\delta^2$ is taken as a signed threshold. In an exam, say which convention you use.</p>
<p><strong>Check.</strong> D1: 10 trials, 3414 spikes, rank 70: both projections identified, error $2\times10^{-4}$. D2: feedback left out of $q$: error 2.05. D3: 9 trials: rank 63. D4: one trial gives 341 measurements from the two neurons, rank 7.</p>
<p><strong>If an assumption is dropped.</strong> Leave the feedback out of $q$ and the fit is wrong (D2). Present the inputs one at a time if you can (then each filter is a SISO problem); if you cannot, as in olfaction, you need $M$ times as many independent trials.</p>
"""))

CARDS.append(dict(lec=12, cid="L12.6", title="Why spike-time shifts measure a neuron's iPRC", tag="PROVE",
    meta="L12 slides 46–50 · book §14.1–14.2, eqs 14.1–14.4 · I/O equivalence is KNOW (guide 1, cards L4.5–L4.6)",
    question="Why can a Hodgkin-Huxley neuron's iPRC be identified from spike times alone?",
    idea="For weak inputs an oscillating neuron behaves like a PIF neuron: the next spike comes early or late by the projection of the input onto its iPRC. So each interspike interval is one linear measurement of the iPRC, and with stimuli from the trigonometric space it is a measurement of the iPRC's projection $\\mathcal P\\varphi^1$. The iPRC has taken the place of the filter in a channel identification machine.",
    figs=[("g5-iprc", "The iPRC $\\varphi^1$ of the Hodgkin-Huxley neuron (book constants, rest at 0 mV) at $I = 70\\ \\mu$A/cm², period 7.575 ms, computed by Winfree's method: a 0.05 mV kick at each phase, and the change in the next spike time. The neuron ignores input during the spike, is delayed by input during early recovery, and is advanced by input just before the next spike. Units: ms of advance per mV of kick.")],
    words=[("Limit cycle", "The periodic orbit a neuron settles on under constant current; its period is $\\delta$ (here 7.575 ms)."),
           ("iPRC $\\varphi^1$", "Infinitesimal phase response curve: spike-time advance per unit voltage kick, as a function of the time since the last spike."),
           ("Reduced PIF neuron", "Integrates the input weighted by the iPRC: $\\int_{t_k}^{t_{k+1}}\\varphi^1(s - t_k)v(s)\\,ds = \\delta - (t_{k+1} - t_k)$."),
           ("Conditional iPRC $\\varphi^1_k$", "For strong inputs: an iPRC (and threshold $\\delta_k$) that changes from spike to spike with the input."),
           ("Phase advance $q_k$", "$\\delta - (t_{k+1}-t_k)$: positive if the spike came early."),
           ("Spike-triggered waveform", "A test current started at a spike, so time in the formulas is measured from that spike.")],
    body=r"""<p><strong>Needs first.</strong> Guide 1 cards L4.5 (iPRC, Malkin) and L4.6 (PIF neuron, I/O equivalence for weak inputs).</p>
<p><strong>Formal statement.</strong> The neuron is $dx/dt = f(x, I) + [v(t), 0, \dots, 0]^T$. For weak $v$ it is I/O-equivalent (to first order) to the reduced PIF neuron $\int_{t_k}^{t_{k+1}}\varphi^1(s - t_k, I)\,v(s)\,ds = q_k = \delta - (t_{k+1} - t_k)$ (KNOW). For $u \in \mathcal H$ with period $T$ and $t_{k+1} - t_k \le T$,</p>
""" + disp(r"\int_{t_k}^{t_{k+1}}\varphi^1(t - t_k)\,u(t)\,dt = \int_0^Tu(s)\,(\mathcal P\varphi^1)(s - t_k)\,ds = \langle\mathcal P\varphi^1, \phi_k\rangle,\qquad \phi_k \in \mathcal H.") + deriv([
    ("$\\int_{t_k}^{t_{k+1}}\\varphi^1(s - t_k)u(s)\\,ds = q_k$", "KNOW: PIF I/O equivalence (Lecture 4)"),
    ("Substitute $t = s - t_k$ and $u(t + t_k) = \\int_0^Tu(s)\\overline{K(s, t + t_k)}\\,ds$", "reproducing property ($u \\in \\mathcal H$)"),
    ("$= \\int_0^Tu(s)\\int_0^{t_{k+1}-t_k}\\varphi^1(t)\\overline{K(t, s - t_k)}\\,dt\\,ds$", "Fubini; $K$ depends on the difference of its arguments"),
    ("Extend the inner integral to $[0, T]$: it is $(\\mathcal P\\varphi^1)(s - t_k)$", "assumption: $\\varphi^1(t) = 0$ for $t &gt; t_{k+1} - t_k$, and $t_{k+1} - t_k \\le T$; definition of $\\mathcal P$"),
    ("A bounded linear functional of $\\mathcal P\\varphi^1$, so $\\langle\\mathcal P\\varphi^1, \\phi_k\\rangle$", "Riesz representation theorem"),
]) + r"""<p><strong>Check.</strong> E3: from 30 weak waveforms the identified projection matches $\mathcal P\varphi^1$ to 5% (card L12.7).</p>
<p><strong>If an assumption is dropped.</strong> For strong inputs the single-orbit iPRC no longer describes the response; the model needs conditional iPRCs $\varphi^1_k$ and thresholds $\delta_k$ that change at each spike (eq. 14.3, slide 48). If the interval exceeds $T$, step 4 fails.</p>
"""))

CARDS.append(dict(lec=12, cid="L12.7", title="Identifying the iPRC, and what the stimulus bandwidth does", tag="PROVE",
    meta="L12 slides 51–58 · book Theorem 30, eq. 14.6, Remarks 62–64, Examples 24–26 · checks E1–E5",
    question="How is $\\mathcal P\\varphi^1$ computed from injected currents and spike times, and how close is it to the true iPRC?",
    idea="Inject $N$ weak waveforms, each starting at a spike, and record by how much each one advances or delays the next spike. Each advance is one measurement, so stacking them gives $q = \\Phi\\psi$ and $\\psi = \\Phi^+q$. What comes out is the iPRC as seen through the bandwidth of the injected currents. At low bandwidth that can look quite different from the true curve, so the electrode's bandwidth shapes every measured iPRC.",
    figs=[("g5-iprc-id", "iPRC identification in the simulated Hodgkin-Huxley neuron (checks E3, E5), with $T = 1.1\\times$ the period, waveforms delivered at spikes, and 30 or more trials. a: at a 120 Hz bandwidth the identified curve follows $\\mathcal P\\varphi^1$, which is a smoothed iPRC. b: at 480 Hz it matches $\\varphi^1$. c: the error against $\\varphi^1$ falls from −4 dB to −26 dB and then levels off; the bandwidth where it levels off measures the iPRC's own bandwidth (Remark 64). The book's example used 524 Hz.")],
    words=[("$\\mathcal P\\varphi^1$", "The projection of the iPRC onto the space of injected currents: the only thing these experiments can return."),
           ("Weak current", "Small enough that the PIF model (first order) holds; here peak 0.3 mV/ms against a bias of 70."),
           ("Delivered every other spike", "Leaving an unperturbed cycle between waveforms so that one perturbation does not affect the next (Remark 63)."),
           ("Electrode bandwidth", "The highest frequency the electrode can inject; it sets $\\Omega$ and so the projection that is measured."),
           ("$n \\ge 2L + N + 1$", "Spike count needed: $2L+1$ unknowns, and each trial of $n^i$ spikes gives $n^i - 1$ measurements.")],
    body=r"""<p><strong>Needs first.</strong> Card L12.6.</p>
<p><strong>Formal statement (Theorem 30, corrected).</strong> Let $u^1,\dots,u^N \in \mathcal H$ be linearly independent weak currents perturbing the neuron on a stable limit cycle. If $n = \sum_in^i \ge 2L + N + 1$, then $(\mathcal P\varphi^1)(t) = \sum_{l=-L}^L\psi_le_l(t)$ with $\psi = \Phi^+q$, $\Phi = [\Phi^1;\dots;\Phi^N]$ of blocks $(n^i - 1)\times(2L+1)$, $[q^i]_k = \delta - (t^i_{k+1} - t^i_k)$, and</p>
""" + disp(r"[\Phi^i]_{kl} = \frac1{\sqrt T}\Bigg[\sum_{\substack{m=-L\\m\ne-l}}^{L}\frac{u^i_m\,L\,\big[e_{l+m}(t^i_{k+1}) - e_{l+m}(t^i_k)\big]}{j(l+m)\Omega} + \frac{u^i_{-l}\,(t^i_{k+1} - t^i_k)}{\sqrt T}\Bigg].") + r"""<p>Slide 52 and book eq. 14.6 print the last term without the $1/\sqrt T$. The course's chapter 14 notebook (<code>decode_prc</code> in the course's interactive textbook) uses the corrected term: its $m = -l$ term is $u^i_{-l}e_{-l}(t_k)(t_{k+1} - t_k)/\sqrt T$, and $e_{-l}$ carries the other $1/\sqrt T$.</p>
""" + deriv([
    ("$\\mathcal P\\varphi^1 = \\sum_l\\psi_le_l$, so $q^i_k = \\sum_l\\psi_l\\,\\overline{\\phi^i_{lk}}$ with $\\overline{\\phi^i_{lk}} = \\mathcal L^i_k(e_l)$", "card L12.6; linearity"),
    ("$\\mathcal L^i_k(e_l) = \\int_{t^i_k}^{t^i_{k+1}}u^i(s)\\,e_l(s)\\,ds$", "slide 54 (time measured from the spike that starts the waveform)"),
    ("$u^ie_l = \\sum_mu^i_me_me_l = \\frac1{\\sqrt T}\\sum_mu^i_me_{l+m}$", "$e_me_l = e_{l+m}/\\sqrt T$"),
    ("$\\int_{t_k}^{t_{k+1}}e_p = \\frac{L\\,(e_p(t_{k+1}) - e_p(t_k))}{jp\\Omega}$ for $p\\ne0$, and $\\int_{t_k}^{t_{k+1}}e_0 = \\frac{t_{k+1} - t_k}{\\sqrt T}$", "calculus; $e_0 = 1/\\sqrt T$; check E1"),
    ("Stack trials; $r(\\Phi) = 2L + 1$ needs $n - N \\ge 2L + 1$; $\\psi = \\Phi^+q$", "counting; card L13.1"),
]) + r"""<p><strong>The approximation in step 2.</strong> The derivation of card L12.6 integrates over the whole period $[0, T]$; step 2 integrates over the interval only, which treats $\mathcal P\varphi^1$ as zero between the next spike and $T$. That holds when $T$ is close to the neuron's period (the book's example chose $T$ = 7.63 ms against a period of 7.627 ms). The full-period form gives, for a waveform started at the spike, simply $[\Phi^i]_{kl} = u^i_{-l}$. In E3 it was slightly more accurate (2.7% against 5.4%). The course's chapter 14 notebook keeps the interval form and makes it accurate by choosing $T$ as the smallest value at or above the neuron's period. See the office-hours item.</p>
<p><strong>What is identified (Remarks 62, 64).</strong> $\mathcal P\varphi^1$, which depends on the bandwidth of the injected current and so on the electrode. Different electrodes can give different "iPRCs" of the same neuron; the bandwidth at which the error stops falling estimates the iPRC's bandwidth.</p>
<p><strong>Check.</strong> E1–E2: the corrected entries match quadrature to $4\times10^{-8}$. E3: 30 waveforms, $L = 4$: error against $\mathcal P\varphi^1$ 5.4%. E4: the printed formula: 63%. E5: bandwidth sweep, picture c.</p>
<p><strong>If an assumption is dropped.</strong> Strong waveforms break the PIF model (the advance is no longer linear in $u$). Waveforms on consecutive spikes interact (Remark 63). The printed eq. 14.6 gives the wrong answer (E4).</p>
"""))

CARDS.append(dict(lec=12, cid="L12.8", title="Receptive fields in front of a biophysical spike generator", tag="PROVE",
    meta="L12 slides 59–61 · book §14.3, Theorem 31, Remark 65, Example 27 · the course's chapter 14 notebook, section 9 · checks S1–S3",
    question="Once a neuron's iPRCs are known, how are the dendritic receptive fields that process its spiking inputs identified?",
    idea="Exactly as the MISO machine with spike-train inputs of guide 4, except that the IAF's flat weight over each interval becomes the neuron's iPRC. Because the input current wanders, each interval needs the iPRC of the limit cycle the neuron is on at the time. Read it off the interval's length, as guide 2's card L6.5 does. With one iPRC for every interval the error stays near 23%; with an iPRC per interval it falls to 3%.",
    figs=[("g5-circuit-bsg", "Spike trains from $M$ presynaptic cells pass through temporal receptive fields; their summed current drives a Hodgkin-Huxley spike generator. First identify the spike generator (cards L12.6–L12.7), then the receptive fields."),
          ("g5-bsg", "Simulation (checks S1–S3). Two Poisson spike trains (40 per second) pass through two smooth receptive fields (memory 80 ms) and ride on a bias $I_b = 10$ µA/cm², so the current stays between 7.1 and 10.7. The Hodgkin-Huxley neuron (book constants, rest at 0 mV) fires 22–23 times per 340 ms trial. Space: $L = 12$, $T = 240$ ms (50 Hz), 50 unknowns. iPRCs by Winfree's method at 27 currents from 7 to 13.5 µA/cm². a, b: from 20 trials, conditional iPRCs recover both projections (dashed, 3% error); one iPRC at the bias (orange) misses the troughs (23%). c: error against the number of trials; reading only the interval lengths (rate) stays near 85%.")],
    words=[("Presynaptic spike trains $s^m$", "Inputs $\\sum_k\\delta(t - s^m_k)$ from $M$ cells, recorded extracellularly."),
           ("$\\mathcal Ps^m$", "The spike train with each spike replaced by the reproducing kernel: $\\mathbb 1_{[0,T]}s^m * K(\\cdot, 0)$, with coefficients $s^m_l$."),
           ("Biophysical spike generator (BSG)", "A conductance-based model (Hodgkin-Huxley, Morris-Lecar, ...) that turns current into spikes."),
           ("Conditional iPRC $\\varphi^1_k$", "The iPRC of the limit cycle whose period equals the interval $t_{k+1} - t_k$; one per interval, taken from a family computed once.")],
    body=r"""<p><strong>Needs first.</strong> Cards L12.6–L12.7; guide 4 card L11.6 (spike-train inputs); guide 2 card L6.5 (conditional iPRCs).</p>
<p><strong>Statement (Theorem 31).</strong> With the conditional iPRCs known, $T \ge S$ and $L$, $\Omega$ large enough, $(\mathcal Ph^m)(t) = \sum_lh^m_le_l(t)$ with $h = \Phi^+q$, $h = [h^1_{-L},\dots,h^1_L,\dots,h^M_{-L},\dots,h^M_L]^T$, provided $r(\Phi) = M(2L+1)$. The $i$-th row block is $[\Phi^{1i},\dots,\Phi^{Mi}]$ with</p>
""" + disp(r"[\Phi^{mi}]_{kl} = \sqrt T\,s^{mi}_l\int_{t^i_k}^{t^i_{k+1}}\varphi^1_k(t - t^i_k)\,e_l(t)\,dt,\qquad s^{mi}_l = \langle\mathcal Ps^{mi}, e_l\rangle,\qquad q^i_k = (\hat I_k - I_b)\int_0^{t^i_{k+1}-t^i_k}\varphi^1_k(t)\,dt,") + r"""<p>where $\varphi^1_k$ is the iPRC at $\hat I_k = T^{-1}(t^i_{k+1} - t^i_k)$. The book writes the right side as $\delta_k - (t_{k+1} - t_k)$ with $\delta_k$ the conditional PIF's threshold (eq. 14.3). Choosing the operating point so that $\delta_k$ equals the interval moves that information into the offset $\hat I_k - I_b$: the form used here and in guide 2. The neuron must fire at least $M(2L+1) + N$ spikes in total (Remark 65).</p>
""" + deriv([
    ("On $[t_k, t_{k+1}]$: $\\int\\varphi^1_k(t - t_k)\\,[I(t) - \\hat I_k]\\,dt = T(\\hat I_k) - (t_{k+1} - t_k)$", "KNOW: conditional PIF, first order (eq. 14.3; card L12.6)"),
    ("Choose $\\hat I_k = T^{-1}(t_{k+1} - t_k)$, so the right side is 0", "the period curve $T(I)$ is decreasing, so invertible (guide 1, card L4.6)"),
    ("$I(t) = I_b + \\sum_m(s^m * h^m)(t) \\approx I_b + \\sum_m(\\mathcal Ps^m * \\mathcal Ph^m)(t)$ for $t \\ge S$ in the window", "Theorem 25: spikes replaced by the reproducing kernel (guide 4, card L11.6)"),
    ("$(\\mathcal Ps^m * \\mathcal Ph^m)(t) = \\sqrt T\\sum_lh^m_ls^m_le_l(t)$", "convolution multiplies coefficients (guide 4, card L11.2)"),
    ("$\\sum_m\\sum_lh^m_l\\big[\\sqrt Ts^m_l\\int\\varphi^1_k(t - t_k)e_l(t)\\,dt\\big] = (\\hat I_k - I_b)\\int_0^{t_{k+1}-t_k}\\varphi^1_k$", "steps 1–4; linearity"),
    ("Stack over intervals and trials; $h = \\Phi^+q$ when $r(\\Phi) = M(2L+1)$", "card L13.1"),
]) + r"""<p>The course's chapter 14 notebook does the same with a bank of iPRCs indexed by period.</p>
<p><strong>Check.</strong> S1: 20 trials, 197 measurements for 50 unknowns, intervals after the 80 ms memory: both projections recovered to 3% (2.5% and 3.7%); from 8 trials on the error is already 3%. The book's Example 27 reports about −27 dB (4.5%). S3: one trial gives 10 measurements, rank 10 of 50.</p>
<p><strong>If an assumption is dropped.</strong> One iPRC, at the bias, for every interval: 23% (S2). The interval lengths alone, with no iPRC weighting: 85%. A current outside the iPRC family's range would force clamped iPRCs; the inputs here were scaled so the current stays inside it. Intervals inside the filters' memory are not usable (guide 4, card L11.6).</p>
<p><strong>Compare.</strong> Guide 4 card L11.6 has the same formula with $\varphi^1_k \equiv 1$ (ideal IAF).</p>
"""))

CARDS.append(dict(lec=13, cid="L13.1", title="The identification machine as least squares", tag="PROVE",
    meta="L13 slides 14–18 · book Remark 66, §11.3.3 · checks F1–F2",
    question="Why is $h = \\Phi^+q$ the right answer, and what does it minimize?",
    idea="Two derivations give the same answer. The original one uses Riesz: the measurements are exactly $q = \\Phi h$. The alternative chooses the $\\mathcal Ph$ whose predicted measurements are closest, in sum of squares, to the recorded ones. When $\\Phi$ has full column rank both give $\\Phi^+q$. When it does not, $\\Phi^+q$ is the smallest of the many best fits, and it is not $\\mathcal Ph$.",
    figs=[("g5-ls", "Least squares as a projection. The recorded vector $q$ is projected onto the set of all possible predictions $\\Phi h$; the residual is perpendicular to that set. With exact data $q$ lies in the set and the residual is zero.")],
    words=[("Residual", "$\\Phi h - q$: predicted minus recorded measurements."),
           ("Normal equations", "$\\Phi^H\\Phi h = \\Phi^Hq$: the residual is orthogonal to every column of $\\Phi$."),
           ("Full column rank", "$r(\\Phi)$ equals the number of unknowns; then the least-squares solution is unique."),
           ("Conjugate transpose $A^H$", "Transpose and complex-conjugate; needed because $\\Phi$ and $h$ are complex.")],
    body=r"""<p><strong>Needs first.</strong> Guide 2 card L7.4 (least squares and the pseudo-inverse); card L12.3, step 1.</p>
<p><strong>Formal statement.</strong></p>
""" + disp(r"\min_{\mathcal Ph\in\mathcal H}\sum_{i=1}^N\sum_{k=1}^{n^i-1}\big(\langle\mathcal Ph, \phi^i_k\rangle - q^i_k\big)^2 = \min_{h\in\mathbb C^{2L+1}}\|\Phi h - q\|^2;\qquad r(\Phi) = 2L+1\ \Rightarrow\ h = (\Phi^H\Phi)^{-1}\Phi^Hq = \Phi^+q.") + deriv([
    ("$\\mathcal Ph = \\sum_lh_le_l$, so $\\langle\\mathcal Ph, \\phi^i_k\\rangle = \\sum_l[\\Phi^i]_{kl}h_l$", "card L12.3, step 1"),
    ("The sum of squared residuals is $J(h) = \\|\\Phi h - q\\|^2 = h^H\\Phi^H\\Phi h - 2\\,\\mathrm{Re}(q^H\\Phi h) + q^Hq$", "algebra"),
    ("$J$ is convex; $\\nabla J = 2(\\Phi^H\\Phi h - \\Phi^Hq) = 0$", "calculus (gradient in $\\bar h$)"),
    ("Full column rank: $\\Phi^H\\Phi$ invertible, $h = (\\Phi^H\\Phi)^{-1}\\Phi^Hq = \\Phi^+q$", "linear algebra"),
    ("Rank deficient: the minimizers form an affine set; $\\Phi^+q$ is the one of least norm", "property of the pseudo-inverse (Lecture 7)"),
]) + r"""<p><strong>Check.</strong> F1: for a full-rank $\Phi$, pseudo-inverse, normal equations and a least-squares solver agree to $10^{-10}$. F2: for a rank-deficient $\Phi$, $\Phi^+q$ is the smallest-norm solution, and Tikhonov tends to it as $\lambda\to0$.</p>
<p><strong>If an assumption is dropped.</strong> If $r(\Phi)$ is below the number of unknowns, least squares still returns an answer, the smallest-norm one, but it is not $\mathcal Ph$ (B3: error 0.47 with one trial too few).</p>
"""))

CARDS.append(dict(lec=13, cid="L13.2", title="Noisy measurements: random thresholds and stochastic channels", tag="ASSUMPTION",
    meta="L13 slides 19, 25–26 · book §15.1, §15.2 · checks G2–G3",
    question="How is noise modelled, and what does a threshold that varies from spike to spike do to the t-transform?",
    idea="Any error in the channel or the spike generator shows up as an error on each measurement $q_k$. A random threshold is the standard example: the integral at each spike is $C\\delta_k$ instead of $C\\delta$, which adds $C(\\delta_k - \\delta)$ to the right-hand side. Stochastic ion channels do the same to a Hodgkin-Huxley neuron through spike-time jitter.",
    figs=[("g5-tikhonov", "The chapter 15 circuit ([Filter]-[Ideal IAF], $L = 5$, $T = 0.2$ s, $b = 0.3$, $\\delta = 0.005$, thresholds with standard deviation $0.1\\delta$), 40 noise draws (checks G3–G5). a: mean error against $\\mathcal Ph$ as a function of $\\lambda$; dotted lines are least squares. b: one noisy draw: least squares and Tikhonov estimates against $\\mathcal Ph$ and $h$.")],
    words=[("Additive measurement noise $\\varepsilon_k$", "$\\langle\\mathcal Ph, \\phi_k\\rangle = q_k + \\varepsilon_k$, with $\\varepsilon_k \\sim \\mathcal N(0, \\sigma^2)$ independent."),
           ("Random threshold $\\delta_k$", "A threshold drawn anew for each spike, $\\delta_k \\sim \\mathcal N(\\delta, (0.1\\delta)^2)$ in the examples."),
           ("Stochastic conductances", "Gating variables driven by Brownian noise, $dX = f(X)dt + [I(t),0,0,0]^Tdt + [0, dW_2, dW_3, dW_4]^T$."),
           ("Spike-time jitter", "The spread of interspike intervals under constant input caused by channel noise.")],
    body=r"""<p><strong>Needs first.</strong> Guide 4 card L11.2 (the noiseless t-transform).</p>
<p><strong>Formal statement.</strong> The noise model is</p>
""" + disp(r"\langle\mathcal Ph, \phi_k\rangle = q_k + \varepsilon_k,\qquad \varepsilon_k\sim\mathcal N(0, \sigma^2)\ \text{i.i.d.}") + r"""<p>Random threshold: $\int_{t^i_k}^{t^i_{k+1}}(u^i * h)\,dt = C\delta_k - b(t^i_{k+1} - t^i_k) = \big[C\delta - b(t^i_{k+1} - t^i_k)\big] + C(\delta_k - \delta) = q^i_k + \varepsilon^i_k$, so $\varepsilon^i_k \sim \mathcal N\big(0, (0.1C\delta)^2\big)$. Stochastic conductances (§15.2): to first order the neuron is a PIF neuron with random thresholds, $\int_{t_k}^{t_{k+1}}\varphi^1_k(t - t_k)I(t)\,dt = q_k + \varepsilon_k$.</p>
<p><strong>Consequence.</strong> With noise no method identifies $\mathcal Ph$ exactly; one can only choose an estimate that is best for some cost (card L13.3).</p>
<p><strong>Check.</strong> G2: without noise, least squares identifies $\mathcal Ph$ to $1.5\times10^{-7}$ from 22 measurements. G3: with the random threshold, the mean error over 40 draws is 31% (−10 dB). Here the signal is weak ($|v| \le 0.2 &lt; b$), so each measurement's noise is a sizeable fraction of it. The book's example reports −31.8 dB because its stimuli are normalized to peak 1 before filtering, so the filter output is several times the bias ($b + v$ swings between about −2 and 2, chapter 15 notebook): the same noise is then a much smaller fraction of each measurement.</p>
<p><strong>Note.</strong> Chapter 15's text gives the mean threshold as 0.05; its figure, the slide and the course's chapter 15 notebook use 0.005, which gives the stated 13 spikes per trial.</p>
"""))

CARDS.append(dict(lec=13, cid="L13.3", title="Tikhonov regularization", tag="PROVE",
    meta="L13 slides 20–24, 26 · book Theorem 32, eqs 15.1–15.3; Theorems 33–34 (KNOW) · checks G1, G4–G5, F2",
    question="What estimate of $\\mathcal Ph$ should be used when the measurements are noisy, and how is it computed?",
    idea="Least squares fits the noise as faithfully as the signal, and when $\\Phi$ is close to singular it amplifies it. Tikhonov adds a penalty $\\lambda\\|\\widehat{\\mathcal Ph}\\|^2$, accepting a small bias toward zero in exchange for much less sensitivity to the noise. The answer is still one linear solve, and it needs no rank condition.",
    figs=[("g5-tikhonov", "Same simulation as card L13.2. With two stimuli (22 measurements for 11 unknowns) the gain is small, −10.1 to −10.8 dB. With one stimulus (11 measurements) least squares amplifies the noise (−1.7 dB) and Tikhonov recovers −5.6 dB. Too large a $\\lambda$ shrinks the estimate to zero (0 dB).")],
    words=[("Bi-criterion problem", "Minimize two things at once, misfit and size, with $\\lambda$ setting the exchange rate."),
           ("Regularization weight $\\lambda$", "$\\lambda &gt; 0$: larger means smaller, smoother estimates and less noise, but more bias."),
           ("Shrinkage", "Tikhonov pulls every coefficient toward 0, most strongly along directions $\\Phi$ barely measures."),
           ("Bias–variance trade-off", "Least squares: no bias, large noise sensitivity. Tikhonov: some bias, smaller sensitivity.")],
    body=r"""<p><strong>Needs first.</strong> Cards L13.1–L13.2.</p>
<p><strong>Formal statement (Theorem 32).</strong></p>
""" + disp(r"\min_{\widehat{\mathcal Ph}\in\mathcal H}\ \sum_{i=1}^N\sum_{k=1}^{n^i-1}\big(\langle\widehat{\mathcal Ph}, \phi^i_k\rangle - q^i_k\big)^2 + \lambda\|\widehat{\mathcal Ph}\|^2_{\mathcal H}\quad\Longrightarrow\quad(\widehat{\mathcal Ph})(t) = \sum_{l=-L}^Lh_le_l(t),\ \ h = (\Phi^H\Phi + \lambda I)^{-1}\Phi^Hq.") + deriv([
    ("The minimizer lies in $\\mathcal H$: $\\widehat{\\mathcal Ph} = \\sum_lh_le_l$", "the problem is posed on $\\mathcal H$"),
    ("$\\|\\widehat{\\mathcal Ph}\\|^2_{\\mathcal H} = \\|h\\|^2$", "Parseval (orthonormal basis)"),
    ("The objective becomes $\\|\\Phi h - q\\|^2 + \\lambda\\|h\\|^2$", "card L13.1, step 1"),
    ("$J(h) = h^H\\Phi^H\\Phi h - 2\\,\\mathrm{Re}(q^H\\Phi h) + q^Hq + \\lambda h^Hh$", "algebra"),
    ("$\\nabla J = 2(\\Phi^H\\Phi + \\lambda I)h - 2\\Phi^Hq = 0$", "calculus"),
    ("$\\Phi^H\\Phi + \\lambda I$ is positive definite for $\\lambda &gt; 0$, so $h = (\\Phi^H\\Phi + \\lambda I)^{-1}\\Phi^Hq$, unique, with no rank condition", "linear algebra"),
    ("$\\lambda \\to 0$: $h \\to \\Phi^+q$, the smallest-norm least-squares solution", "check F2"),
]) + r"""<p><strong>The same formula elsewhere (KNOW).</strong> Theorem 33: the iPRC from noisy spikes, $\psi = (\Phi^H\Phi + \lambda I)^{-1}\Phi^Hq$ with $\Phi$ of eq. 14.6. Theorem 34: receptive fields in front of a noisy Hodgkin-Huxley neuron, with $[\Phi^{mi}]_{kl} = \sqrt T s^{mi}_l\int\varphi^1(t - t^i_k)e_l(t)dt$. The book's examples reach about −24 dB.</p>
<p><strong>Check.</strong> G1: the closed form equals the solution of the augmented least-squares problem $[\Phi; \sqrt\lambda I]h \approx [q; 0]$. G4–G5: picture.</p>
<p><strong>If an assumption is dropped.</strong> With $\lambda = 0$ the noise passes straight into the estimate; with $\lambda$ too large the estimate shrinks toward zero (G4: 0 dB at $\lambda = 10^{-3}$). The slides give no rule for $\lambda$; G4–G5 choose it with knowledge of $\mathcal Ph$, which an experimenter does not have. The course's notebooks scale it with the number of measurements $n$: $h = (\Phi^H\Phi + n\lambda I)^{-1}\Phi^Hq$ with $\lambda = 10^{-11}$ by default (chapter 15 notebook), so the penalty keeps the same weight per measurement as data accumulate. The right value depends on the units of $q$ and $\Phi$.</p>
"""))

REVIEW_MAP = r"""<h2>Course review, slides 27–84: where each part is</h2>
""" + table(["L13 slides", "Topic", "Where in the guides"], [
    ["27–40", "Identification: bandlimited and periodic stimuli, duality, PIF, MISO, spike inputs, multidimensional CIMs", "Lectures 10–11 guide; this guide, Lecture 12"],
    ["41–52", "Hodgkin-Huxley neuron, ideal memristor, K⁺ and Na⁺ channels as memconductances, reduced models", "Lectures 2–5 guide, cards L2.4–L2.5, L3.1–L3.3"],
    ["53–57", "I/O equivalence with multiplicative coupling: HH neuron as an IAF (and, with feedback, an ASDM)", "Lectures 2–5 guide, cards L3.4–L3.5, L4.1"],
    ["58–63", "Additive coupling: PRC, iPRC, phase shift process, PIF neuron", "Lectures 2–5 guide, cards L4.3–L4.6"],
    ["64", "Synaptic conductance models", "Lectures 2–5 guide, cards L5.1–L5.6"],
    ["65–73", "Time encoding: IAF, reconstruction functions, LIF and PIF sampling, ON-OFF with feedback, [Filter]-[IAF]", "Lectures 6–7 guide"],
    ["74–83", "Audio TEMs (cochlea, gammatone filterbanks) and video TEMs (receptive fields, natural scenes)", "Lectures 8–9 guide"],
])

# =====================================================================================  PASS 2
PASS2 = [
    dict(lec=12, cid="L12.1", tag="DEFINITION",
         prompts=[r"Define $\mathcal H_n$ (basis, period, inner product, kernel, dimension), the filter space $\mathbb H_n$ and the projection $\mathcal P$. When is $u_n$ real?"],
         answers=[r"$u_n = \sum_{\mathbf l}u_{\mathbf l}e_{\mathbf l}$, $e_{\mathbf l} = \exp(\sum_ijl_i\Omega_ix_i/L_i)/\sqrt{T_1\cdots T_n}$, $T_i = 2\pi L_i/\Omega_i$, $\langle u, w\rangle = \int_{\mathbb D_n}u\bar w$, $K_n = \sum_{\mathbf l}e_{\mathbf l}(\mathbf y)\overline{e_{\mathbf l}(\mathbf x)}$, dimension $\prod(2L_i+1)$. $\mathbb H_n$: $L^1$ kernels supported in $\mathbb D_n$, needs $L_i \ge S_i\Omega_i/2\pi$. $\mathcal Ph_n = \sum h_{\mathbf l}e_{\mathbf l}$, $h_{\mathbf l} = \langle h_n, e_{\mathbf l}\rangle$. Real iff $u_{-\mathbf l} = \overline{u_{\mathbf l}}$."]),
    dict(lec=12, cid="L12.2", tag="PROVE",
         prompts=[r"<strong>(a)</strong> Derive the t-transform of a MultiD [Filter]-[LIF] circuit and show it equals $\langle\mathcal Ph_n, \phi_k\rangle$.",
                  r"<strong>(b)</strong> What fails if the stimulus is not in $\mathcal H_n$?"],
         answers=[r"<strong>(a)</strong> LIF from 0 to $\delta$: $\frac1C\int(b+v)e^{(t-t_{k+1})/RC} = \delta$, so $\int ve^{(t-t_{k+1})/RC} = C\delta + bRC[e^{-\Delta_k/RC}-1] = q_k$. Reproducing property and Fubini: $v(t) = \int u_n(\mathbf y)(\mathcal Ph_n)(\mathbf y', t - y_n)d\mathbf y$. So $q_k = \mathcal L_k(\mathcal Ph_n)$, linear and bounded, hence $\langle\mathcal Ph_n, \phi_k\rangle$ by Riesz.",
                  r"<strong>(b)</strong> The reproducing step fails; $v$ then depends on $h_n$ outside its projection, and $q_k$ is not a function of $\mathcal Ph_n$."]),
    dict(lec=12, cid="L12.3", tag="PROVE",
         prompts=[r"<strong>(a)</strong> Derive $[\Phi^i]_{k\mathbf l}$ for the MultiD [Filter]-[LIF] circuit, and its ideal-IAF limit.",
                  r"<strong>(b)</strong> Where does the sign reversal come from, and what happens if you leave it out?"],
         answers=[r"<strong>(a)</strong> $[\Phi^i]_{k\mathbf l} = \mathcal L^i_k(e_{\mathbf l})$. Space: $\int e_{l}e_{m} = \delta_{m,-l}$; time: $\int e_l(t-s)e_m(s)ds = \sqrt{T_n}e_l(t)\delta_{ml}$. So the bracket is $\sqrt{T_n}u^i_{-\mathbf l', l_n}e_{l_n}(t)$, and $\int e_{l_n}e^{(t-t_{k+1})/RC} = \frac{RCL_n}{\sqrt{T_n}(jl_n\Omega_nRC+L_n)}[\cdot]$, giving $\frac{RCL_n\sqrt{T_n}u^i_{-\mathbf l',l_n}}{jl_n\Omega_nRC+L_n}[e_{l_n}(t_{k+1}) - e_{l_n}(t_k)e^{(t_k-t_{k+1})/RC}]$. $R\to\infty$: $u\,(t_{k+1}-t_k)$ for $l_n = 0$, $u\,L_n\sqrt{T_n}(e_{l_n}(t_{k+1})-e_{l_n}(t_k))/(jl_n\Omega_n)$ otherwise.",
                  r"<strong>(b)</strong> Space is multiplied and integrated (no conjugate, no convolution), so the coefficient that meets $e_{l_i}$ is $u_{-l_i}$. Leaving it out fits the wrong coefficients (B2: error 99%)."]),
    dict(lec=12, cid="L12.4", tag="PROVE",
         prompts=[r"<strong>(a)</strong> Prove that one trial gives at most $2L_n+1$ informative measurements, and derive the minimum number of trials, with and without enough spikes per trial.",
                  r"<strong>(b)</strong> What is special about still images? How many are needed?"],
         answers=[r"<strong>(a)</strong> $v^i = \sum_{l_n}v^i_{l_n}e_{l_n}$: rows of $\Phi^i$ are combinations of $2L_n+1$ vectors. Per $l_n$: $N$ equations in $\prod_{i&lt;n}(2L_i+1)$ unknowns, so $N \ge \prod_{i&lt;n}(2L_i+1)$ if $\nu \ge 2L_n+2$. Otherwise $N \ge \lceil\prod_{i\le n}(2L_i+1)/(\nu-1)\rceil$ (a product; slide 35's sum is a typo).",
                  r"<strong>(b)</strong> Output constant during the image: one measurement per image. $N \ge (2L_1+1)(2L_2+1)$ images, $[\Phi^i]_{k\mathbf l} = u^i_{-l_1,-l_2}(t_{k+1}-t_k)$."]),
    dict(lec=12, cid="L12.5", tag="PROVE",
         prompts=[r"<strong>(a)</strong> For $M$ spatiotemporal inputs into an ON-OFF pair with self and cross feedback (known kernels), write both t-transforms with their summation ranges, the entries and block structure of $\Phi$, and the conditions.",
                  r"<strong>(b)</strong> Why do two neurons not reduce the number of trials? What changes if the feedback kernels are unknown?"],
         answers=[r"<strong>(a)</strong> ON: $\int v = \kappa^1\delta^1 - b^1\Delta - \sum_{l\le k}\int h^{11}(s-t^1_l) - \sum_l\int h^{21}(s-t^2_l)\mathbb 1_{t^2_l&lt;t^1_{k+1}}$. OFF: $\int v = -\kappa^2\delta^2 - b^2\Delta + \sum_{l\le k}\int h^{22} + \sum_l\int h^{12}\mathbb 1$. $[\Phi^{ij}]_{k,(m,\mathbf l)} = u^{im}_{-\mathbf l',l_n}\times$ (ideal-IAF time factor); rows over trials and neurons, one column block per input. $r = M\prod(2L_i+1)$; $N \ge M\prod_{i&lt;n}(2L_i+1)$; $\ge 2L_n+1$ measurements per trial in total.",
                  r"<strong>(b)</strong> Both measure the same $v^i$, which has $2L_n+1$ coefficients (D4: rank 7 from 341 measurements). Unknown kernels: replace spikes by reproducing kernels; their coefficients become extra column blocks."]),
    dict(lec=12, cid="L12.6", tag="PROVE",
         prompts=[r"<strong>(a)</strong> State the PIF model of a weakly perturbed oscillator and show its measurements are $\langle\mathcal P\varphi^1, \phi_k\rangle$.",
                  r"<strong>(b)</strong> Which assumptions does the step to $\mathcal P\varphi^1$ use, and what replaces the model for strong inputs?"],
         answers=[r"<strong>(a)</strong> $\int_{t_k}^{t_{k+1}}\varphi^1(s-t_k)v(s)ds = \delta - (t_{k+1}-t_k)$. Reproducing property, Fubini, extend to $[0,T]$: $\int_0^Tu(s)(\mathcal P\varphi^1)(s-t_k)ds$, then Riesz.",
                  r"<strong>(b)</strong> $\varphi^1 = 0$ after the interval and $t_{k+1}-t_k \le T$; weak input. Strong inputs: conditional iPRCs $\varphi^1_k$ and thresholds $\delta_k$ that change at each spike."]),
    dict(lec=12, cid="L12.7", tag="PROVE",
         prompts=[r"<strong>(a)</strong> State Theorem 30 with the entries of $\Phi$ and derive them. What is the spike-count condition?",
                  r"<strong>(b)</strong> What is actually identified, and how does it depend on bandwidth? What is wrong with eq. 14.6 as printed?"],
         answers=[r"<strong>(a)</strong> $\overline{\phi_{lk}} = \int_{t_k}^{t_{k+1}}ue_l = \frac1{\sqrt T}\sum_mu_m\int e_{l+m}$; $\int e_p = L(e_p(t_{k+1})-e_p(t_k))/(jp\Omega)$, $\int e_0 = (t_{k+1}-t_k)/\sqrt T$. $\psi = \Phi^+q$, $q = \delta - (t_{k+1}-t_k)$, $n \ge 2L+N+1$.",
                  r"<strong>(b)</strong> $\mathcal P\varphi^1$: the iPRC through the bandwidth of the injected current (electrode). The error against $\varphi^1$ falls with bandwidth and then levels off. The printed $m = -l$ term lacks $1/\sqrt T$ (E4: 63% error)."]),
    dict(lec=12, cid="L12.8", tag="PROVE",
         prompts=[r"<strong>(a)</strong> Derive the rows of $\Phi$ and the numbers $q_k$ for receptive fields fed by spike trains in front of a Hodgkin-Huxley neuron, using conditional iPRCs.",
                  r"<strong>(b)</strong> What goes wrong with one iPRC for every interval, or with the interval lengths alone? Which intervals may be used?"],
         answers=[r"<strong>(a)</strong> Conditional PIF on each interval: $\int\varphi^1_k(t - t_k)[I - \hat I_k] = T(\hat I_k) - \Delta_k$; pick $\hat I_k = T^{-1}(\Delta_k)$ so the right side is 0. Spikes → reproducing kernel: $I - I_b \approx \sqrt T\sum_m\sum_lh^m_ls^m_le_l$. Rows $\sqrt Ts^{mi}_l\int\varphi^1_k(t - t_k)e_l$, $q_k = (\hat I_k - I_b)\int_0^{\Delta_k}\varphi^1_k$; stack; $h = \Phi^+q$; $r = M(2L+1)$, at least $M(2L+1) + N$ spikes.",
                  r"<strong>(b)</strong> The input moves the neuron between limit cycles, so one iPRC is wrong on most intervals (23% error in simulation, 3% with conditional iPRCs); interval lengths alone carry only the mean current (85%). Only intervals after the filters' memory $S$."]),
    dict(lec=13, cid="L13.1", tag="PROVE",
         prompts=[r"<strong>(a)</strong> Show that the CIM solves a least-squares problem and derive $h = \Phi^+q$ from it.",
                  r"<strong>(b)</strong> What does $\Phi^+q$ return when $\Phi$ is rank deficient?"],
         answers=[r"<strong>(a)</strong> $\sum(\langle\mathcal Ph,\phi_k\rangle - q_k)^2 = \|\Phi h - q\|^2$; $\nabla = 2(\Phi^H\Phi h - \Phi^Hq) = 0$; full column rank gives $(\Phi^H\Phi)^{-1}\Phi^Hq = \Phi^+q$.",
                  r"<strong>(b)</strong> The least-squares solution of smallest norm, which is not $\mathcal Ph$ (B3)."]),
    dict(lec=13, cid="L13.2", tag="ASSUMPTION",
         prompts=[r"State the noise model. Show how a random threshold $\delta_k \sim \mathcal N(\delta, (0.1\delta)^2)$ produces it, and say what noise does to identification."],
         answers=[r"$\langle\mathcal Ph,\phi_k\rangle = q_k + \varepsilon_k$, i.i.d. $\mathcal N(0,\sigma^2)$. $\int(u*h) = C\delta_k - b\Delta = [C\delta - b\Delta] + C(\delta_k-\delta)$, so $\varepsilon \sim \mathcal N(0, (0.1C\delta)^2)$. No loss-free identification; only an optimal estimate."]),
    dict(lec=13, cid="L13.3", tag="PROVE",
         prompts=[r"<strong>(a)</strong> State the Tikhonov problem and derive $h = (\Phi^H\Phi + \lambda I)^{-1}\Phi^Hq$.",
                  r"<strong>(b)</strong> What happens as $\lambda\to0$ and as $\lambda$ grows? When does regularization help most?"],
         answers=[r"<strong>(a)</strong> $\min\sum(\langle\widehat{\mathcal Ph},\phi^i_k\rangle - q^i_k)^2 + \lambda\|\widehat{\mathcal Ph}\|^2$; Parseval: $\|\Phi h - q\|^2 + \lambda\|h\|^2$; gradient $2(\Phi^H\Phi+\lambda I)h - 2\Phi^Hq = 0$; positive definite, so unique.",
                  r"<strong>(b)</strong> $\lambda\to0$: $\Phi^+q$. Large $\lambda$: shrinks toward 0. Helps most when $\Phi$ is close to singular (G5: one stimulus, −1.7 to −5.6 dB)."]),
]

PASS2_HEAD = {12: "Lecture 12: multidimensional receptive fields and spike generators", 13: "Lecture 13: least squares, noise and Tikhonov"}

# =====================================================================================  VERIFICATION TEXT
VERIF_INTRO = r"""<p>Every circuit is simulated directly: integrate-and-fire neurons on a time grid (step 20–100 µs, trapezoid rule, interpolated threshold crossings), the Hodgkin-Huxley neuron by RK4 (step 0.01 ms). For card L12.8 the iPRC family is computed by Winfree's method: a 0.05 mV kick every 0.1 ms of phase, the spike advance divided by the kick, at 27 currents. Receptive-field outputs are computed by direct numerical convolution of the kernel with the stimulus, not by the formula being tested. Identification uses only the stimuli, the known parameters and the spike times; the hidden kernel is used only to score the result. Errors are relative ($\|\hat h - h\|/\|h\|$), on the coefficients unless stated. 38 checks pass: 32 in <code>verify_g5.py</code>, 3 in <code>verify_g5_video.py</code>, 3 in <code>verify_g5_bsg.py</code>.</p>
<h2>Condition satisfied, condition violated</h2>
""" + table(["Result", "Holds when", "With the condition", "Without it"], [
    ["Spatiotemporal CIM (L12.3)", "sign reversal, $N \\ge 2L_1+1$", "5 trials: error $5\\times10^{-6}$", "no reversal: 0.99; 4 trials: rank 28/35"],
    ["Rank per trial (L12.4)", "—", "one trial, 31 measurements: rank 7 = $2L_2+1$", "—"],
    ["Few spikes per trial (L12.4)", "$N \\ge \\lceil\\prod/(\\nu-1)\\rceil$", "12 trials: error $5\\times10^{-4}$", "slide 35's sum, 4 trials: rank 12/35"],
    ["Spatial CIM (L12.4)", "$N \\ge (2L_1+1)(2L_2+1)$", "25 images: error $7\\times10^{-13}$", "24 images: rank 24"],
    ["Video CIM, 3-D (L12.4)", "$N \\ge (2L_1+1)(2L_2+1)$, sign reversal", "25 videos: $2\\times10^{-4}$", "24 videos: rank 168; no reversal: 114%"],
    ["MISO + ON-OFF + feedback (L12.5)", "feedback in $q$; $N \\ge M(2L_1+1)$", "10 trials: error $2\\times10^{-4}$", "no feedback: 2.05; 9 trials: rank 63/70"],
    ["iPRC (L12.7)", "corrected eq. 14.6", "error 5.4%", "printed eq. 14.6: 63%"],
    ["Fields in front of HH (L12.8)", "conditional iPRCs", "3%", "one iPRC: 23%; rate only: 85%"],
    ["Noisy CIM (L13.2–13.3)", "no noise", "error $1.5\\times10^{-7}$", "noise: −10.1 dB; Tikhonov −10.8 (2 stimuli), −1.7 → −5.6 dB (1 stimulus)"],
]) + r"""<p>To rerun: <code>python3 verify_g5.py</code> (NumPy, SciPy, SymPy; about a minute), <code>python3 verify_g5_video.py</code> (15 s) and <code>python3 verify_g5_bsg.py</code> (70 s), then <code>python3 figs_g5.py</code> for the pictures. All use <code>g5_common.py</code>.</p>
"""
