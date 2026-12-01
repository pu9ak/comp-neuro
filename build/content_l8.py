"""Standalone additions for guide 3, Lecture 8."""

OPENER = r"""
<div class="orient">
<h2>Before you start: where Lecture 8 fits</h2>
<p><strong>Where guide 2 left off.</strong> One neuron, one stimulus: each interspike interval is one projection of the stimulus onto a known function, and the stimulus comes back from $c = G^+q$ when the spikes are denser than the Nyquist rate. A filter in front of the neuron just changes the sampling functions (card L7.5).</p>
<p><strong>Lecture 8 runs the same decoder on a population.</strong> One sound, many filters, many neurons, as in the ear. The mathematics barely changes: the matrix $G$ becomes a grid of blocks, one per pair of neurons, and the rate condition becomes a sum over neurons. The idea is new: no single neuron needs to fire fast enough, because the population together supplies the measurements.</p>
{FIG:l8-0-bank|The population encoder. One stimulus feeds $N$ filters; each filter drives its own IAF neuron; one decoder reads all $N$ spike trains together.}
<ul>
<li><strong>Card L8.1</strong>: why hearing is modelled as filters followed by neurons (biology to know).</li>
<li><strong>Card L8.2</strong>: what one neuron in the bank measures about the shared stimulus.</li>
<li><strong>Card L8.3</strong>: decoding all the spike trains at once: the block matrix.</li>
<li><strong>Card L8.4</strong>: how many neurons are enough, and what the filters must do.</li>
<li><strong>Card L8.5</strong>: realistic cochlear filters, leaky neurons, and noise.</li>
</ul>
<p><strong>The maths you need.</strong> Guide 2's cards L7.3 (the general decoder) and L7.5 (a filter in front of a neuron); block matrices; the $L^1$ norm of a filter, $\|h\|_1 = \int|h|$.</p>
</div>
"""

CARDS = {
"card-L8-1": dict(
figs=[("l8-1-cochlea", r"""a: the cochlea as a filter bank. Each place along the basilar membrane responds to a band of frequencies, low at the apex and high at the base; here eight places with centre frequencies from 200 Hz to 8 kHz, each a gammatone filter with a standard auditory bandwidth. Higher-frequency filters are wider. b: two of the filters' impulse responses: a tone at the centre frequency under a rising-then-falling envelope. Slides 12 to 21.""")],
words=[
(r"Cochlea, basilar membrane", r"The coiled inner-ear organ, and the membrane inside it whose vibration depends on frequency and position."),
(r"Hair cells, mechanotransduction", r"Cells whose bending stereocilia convert vibration into an electrical current."),
(r"Tonotopy", r"An ordered map from position to frequency. It appears in the cochlea and again in auditory cortex."),
(r"Filter bank", r"Many filters reading the same input, each passing a different band."),
(r"Cochlear implant", r"A device that splits sound into bands and stimulates the nerve at the matching places."),
]),
"card-L8-2": dict(
figs=[("l8-2-phi", r"""One neuron in the bank, behind a pure 20 ms delay ($h = \delta(t - 0.02)$). Its interval (shaded) measures the delayed signal $v$ through the usual low-passed window $\chi_k$ (green). Expressed as a measurement of the stimulus $u$ itself, the sampling function is $\phi_k = \tilde h * \chi_k$ (blue): the same shape, 20 ms earlier, because the neuron is reporting on input that arrived 20 ms before. Slides 22 to 28.""")],
words=[
(r"Vector filter $\mathbf h$", r"The list of all the neurons' filters, $[h^1, \dots, h^N]$."),
(r"Sampling function $\phi_k^j$", r"$\tilde h^j * g * \mathbb 1_{[t_k^j, t_{k+1}^j]}$: what the $k$-th interval of neuron $j$ measures about $u$."),
(r"Faithful representation", r"The spike trains together determine $u$ exactly: some algorithm recovers it."),
]),
"card-L8-3": dict(
figs=[("l8-3-population", r"""The guide's population experiment. a: eight IAF neurons, each fed a copy of a 40 Hz stimulus delayed by a random amount up to 30 ms. Each fires about 22 times a second, far below the Nyquist rate of 80. b: decoding any one neuron alone fails; the best of the eight misses by 105%. Decoding all eight together, with the block matrix, recovers the stimulus to 5×10⁻⁷. Slides 29 to 40.""")],
words=[
(r"Block matrix", r"$G$ arranged as an $N \times N$ grid of blocks; block $(i, j)$ holds the inner products between neuron $i$'s sampling functions and neuron $j$'s representation functions."),
(r"Stacked vectors", r"All neurons' measurements in one column $q$, all coefficients in one column $c$."),
(r"Delay filter", r"$h^j = \delta(t - \alpha_j)$: neuron $j$ sees $u$ delayed by $\alpha_j$. Its reversal $\tilde h^j$ shifts by $\alpha_j$ the other way."),
]),
"card-L8-4": dict(
figs=[("l8-4-rate", r"""The same population, adding neurons one at a time. a: the guaranteed rate, $\sum_j (b^j - c\|h^j\|_1)/\kappa^j\delta^j$, is 15.6 spikes/s per neuron and passes the Nyquist rate at $N = 6$. The actual rate, 21.7 per neuron, passes it at $N = 4$. b: the error collapses at exactly $N = 4$, from over 100% to 0.4%, then to 10⁻⁵ and below. The theorem's guarantee is sufficient but cautious. With 2 or 3 neurons the error exceeds 100%: the pseudo-inverse fits too few measurements with a large, wrong signal. Slides 29 to 35.""")],
words=[
(r"BIBO stability", r"Bounded input gives bounded output: true when $\|h\|_1 = \int|h(s)|\,ds$ is finite. Then $|h * u| \le \|h\|_1\,c$."),
(r"Guaranteed rate", r"Each neuron's input never drops below $b^j - c\|h^j\|_1$, so it fires at least that divided by $\kappa^j\delta^j$ times per second."),
(r"Spectral coverage", r"Every frequency in $[-\Omega, \Omega]$ must pass through some filter, or no neuron measures it."),
(r"Divergent sum", r"A sum of terms bounded below by a positive number grows without limit, so enough neurons always pass any fixed rate (Theorem 15)."),
]),
"card-L8-5": dict(
figs=[("l8-5-gammatone", r"""A gammatone bank on the same 40 Hz stimulus. a: eight filters centred from 6 to 45 Hz; individually they are bandpass, but together they cover the stimulus band. b: each neuron fires 13 times in 0.6 s; together, 173 spikes/s. $G$ now has to be computed numerically. With a strict pseudo-inverse tolerance (10⁻¹⁰) the error is 13%, because tiny singular values that are really numerical error get inverted. With 10⁻⁶ the error is 0.3%. Slides 41 to 49.""")],
words=[
(r"Gammatone filter", r"$h(t) = a\,t^{n-1}e^{-2\pi bt}\cos(2\pi ft)$: a tone at frequency $f$ under a gamma-shaped envelope. A standard fit to auditory nerve tuning."),
(r"Bandpass", r"Passes a band of frequencies around a centre and blocks frequencies far from it, including zero."),
(r"Noise saturation", r"With noise added before the filters, adding neurons reduces the error only until the noise dominates, because every neuron sees the same noise."),
]),
}

OPENER_TERMS = []
