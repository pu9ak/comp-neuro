"""Standalone additions for guide 4, Lecture 11."""

OPENER = r"""
<div class="orient">
<h2>Before you start: where Lecture 11 fits</h2>
<p><strong>Where Lecture 10 left off.</strong> A neuron's filter is identified from known stimuli and recorded spikes, using the decoders of Lectures 6 to 8 with the roles of signal and filter swapped.</p>
<p><strong>Lecture 11 redoes Lecture 10 with periodic stimuli that have finitely many harmonics</strong> (trigonometric polynomials). Then the unknown filter has only $2L + 1$ coordinates; convolution multiplies coefficients; every integral has a closed form; and “how many spikes?” and “how many trials?” have exact answers, found by counting the rank of a matrix.</p>
{FIG:l11-0-trig|a: a trigonometric polynomial with $L = 5$ over two periods. b: its spectrum, $2L + 1 = 11$ lines spaced $\Omega/L$ apart up to the band edge. The whole signal is these 11 numbers.}
<ul>
<li><strong>Card L11.1</strong>: the space of trigonometric polynomials and its kernel.</li>
<li><strong>Card L11.2</strong>: each spike interval as one row of a matrix $\Phi$ acting on the filter's coefficients.</li>
<li><strong>Card L11.3</strong>: when one recording is enough, and a condition the slides leave out.</li>
<li><strong>Card L11.4</strong>: several recordings from one neuron.</li>
<li><strong>Card L11.5</strong>: several filters feeding one neuron (MISO).</li>
<li><strong>Card L11.6</strong>: spike trains as inputs, for identification deep in the brain.</li>
</ul>
<p><strong>The maths you need.</strong> Fourier series with complex exponentials; orthonormal bases; matrix rank; the pseudo-inverse (card L7.4).</p>
</div>
"""

CARDS = {
"card-L11-1": dict(
figs=[("l11-1-dirichlet", r"""The kernel that reads off a signal's value, $u(s) = \langle u, K(\cdot, s)\rangle$, for the two spaces. For trigonometric polynomials it is the Dirichlet kernel (blue), which repeats every period $T$; for bandlimited signals it is the sinc (orange), which does not. Near the centre the two agree. Slides 12 to 14.""")],
words=[
(r"Trigonometric polynomial", r"A Fourier series with $2L + 1$ terms: a periodic signal with $2L + 1$ spectral lines up to $\Omega$."),
(r"Basis $e_l(t)$", r"$\frac{1}{\sqrt T}e^{jl\Omega t/L}$, orthonormal over one period $T = 2\pi L/\Omega$."),
(r"Coefficients $u_l$", r"$\langle u, e_l\rangle$. For a real signal $u_{-l} = \overline{u_l}$."),
(r"Dirichlet kernel $K(t, s)$", r"$\sum_l e_l(t)\overline{e_l(s)}$: the reproducing kernel of this space, the periodic counterpart of the sinc."),
(r"Complex conjugate $\overline{w}$", r"Needed in the inner product so that the complex basis is orthonormal."),
]),
"card-L11-2": dict(
figs=[("l11-2-diagonal", r"""Convolution is diagonal in the Fourier basis. a: the stimulus's coefficients, known. b: the filter's coefficients, unknown. c: the coefficients of $u * h$ are their products, $\sqrt T\,u_lh_l$, harmonic by harmonic. So integrating $u * h$ over a spike interval gives a known linear combination of the unknown $h_l$: one row of $\Phi$ per interval. Slides 15 to 20.""")],
words=[
(r"Measurement matrix $\Phi$", r"One row per interspike interval, one column per harmonic; $q = \Phi h$."),
(r"Periodic convolution", r"$\int_0^T u(s)w(t - s)\,ds$, with $w$ wrapped around the period."),
(r"Filter fits in a period", r"$T_2 - T_1 \le T$. Otherwise the filter's tail wraps around and the identified coefficients are those of the wrapped filter."),
(r"Riesz representation", r"Every bounded linear measurement is an inner product with some fixed function; here the rows of $\Phi$ are that function's coefficients."),
]),
"card-L11-3": dict(
figs=[("l11-3-onepair", r"""One period of one recording, $L = 5$, so 11 unknown coefficients (bars: true; dots: identified). a: the stimulus has energy at every harmonic. 20 spikes give 19 rows, rank 11 of 11, and the filter comes out to 3×10⁻⁹. b: the same experiment with a stimulus that has no energy at harmonic 3. The rank drops to 9, and $h_{\pm3}$ come out as 0: nothing in the data depends on them, however many spikes there are. Slides 19 to 22.""")],
words=[
(r"Rank", r"The number of independent rows (or columns) of a matrix. Identifying $2L + 1$ coefficients needs rank $2L + 1$."),
(r"Spike count $n \ge 2L + 2$", r"$n$ spikes give $n - 1$ intervals, hence $n - 1$ rows. Necessary, not sufficient."),
(r"Hidden condition $u_l \ne 0$", r"Every harmonic must be present in the stimulus, or that column of $\Phi$ is zero."),
]),
"card-L11-4": dict(
figs=[("l11-4-trials", r"""$L = 12$, so 25 unknowns, and a neuron that fires about 12 times per period. a: one trial gives rank 11; each further trial with a new stimulus adds rows, and three trials reach the full rank of 25. b: the error is 88% with one trial and 36% with two, then drops to 10⁻⁸ once the rank is full. Each trial of $n_i$ spikes gives $n_i - 1$ rows, so $N$ trials need $2L + N + 1$ spikes in total. Slides 23 to 27.""")],
words=[
(r"Stacked system", r"$\Phi = [\Phi^1; \dots; \Phi^N]$ and $q = [q^1; \dots; q^N]$: all trials' rows in one matrix."),
(r"Spike budget", r"$\sum_i n_i \ge 2L + N + 1$: each trial loses one row to its first spike."),
]),
"card-L11-5": dict(
figs=[("l11-5-miso", r"""Two filters feeding one ASDM neuron ($M = 2$, $L = 5$, so 22 unknowns). a: one trial gives 23 measurements but only rank 11, because at each harmonic the data constrain only the sum $u_l^1h_l^1 + u_l^2h_l^2$. Two trials, with the two channels mixed differently, reach rank 22. b: both filters identified from four trials (dashed), error 3×10⁻⁴. Slides 31 to 41.""")],
words=[
(r"MISO", r"Multiple input, single output: several filtered stimuli summed into one neuron."),
(r"Confounding", r"In one trial the filters appear only through one combination per harmonic, so they cannot be told apart."),
(r"Mixing condition", r"For each harmonic $l$, the trials' weight vectors $(u_l^{i1}, \dots, u_l^{iM})$ must be independent; in particular at least $M$ trials are needed."),
]),
"card-L11-6": dict(
figs=[("l11-6-spikes", r"""Spike trains as inputs. a: nine presynaptic spikes in one period, each replaced by a Dirichlet kernel ($L = 20$, 100 Hz band): the spike train's projection onto the space of trigonometric polynomials. b: what the dendrite actually receives, one copy of the filter per spike, against the projected version. They differ by 7% here; the gap shrinks as $L$ and $\Omega$ grow. With this substitution the MISO machinery of card L11.5 identifies filters whose inputs are other neurons' spikes. Slides 42 to 50.""")],
words=[
(r"Spike train $s(t)$", r"$\sum_k\delta(t - s_k)$: impulses at the presynaptic spike times."),
(r"Projected spike train $\mathcal Ps$", r"$\sum_k K(\cdot, s_k)$, with coefficients $\sum_k\overline{e_l(s_k)}$."),
(r"Approximation, not identity", r"$K(\cdot, s_k) * h \to h(\cdot - s_k)$ only as $L$ and $\Omega$ grow; near the window's start, earlier spikes still matter through the filter's memory."),
]),
}

OPENER_TERMS = []
