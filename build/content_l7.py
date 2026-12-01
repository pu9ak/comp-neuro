"""Standalone additions for guide 2, Lecture 7."""

OPENER = r"""
<div class="orient">
<h2>Before you start: where Lecture 7 fits</h2>
<p><strong>Where Lecture 6 left off.</strong> Six decoders, all of the form $c = G^+q$, each derived separately.</p>
<p><strong>Lecture 7 explains why they are all the same</strong>, using linear algebra on signals. Signals are vectors. Each spike interval hands the reader one projection of the stimulus onto a known vector, a sampling function. Enough projections determine the vector, and finding it is one linear system.</p>
{FIG:l7-0-geometry|Two dimensions standing in for infinitely many. The reader never sees $u$, only $q_1$ and $q_2$, its projections onto directions it knows. Two independent directions in a plane determine $u$. In the space of bandlimited signals the same holds when there are enough spikes.}
<ul>
<li><strong>Card L7.1</strong>: signals as vectors; reading a signal's value is a projection onto a sinc.</li>
<li><strong>Card L7.2</strong>: every t-transform from Lecture 6 is a projection, and a table of the sampling functions.</li>
<li><strong>Card L7.3</strong>: the general decoder. Measure with one set of functions, build with another; $G$ is the table of their inner products.</li>
<li><strong>Card L7.4</strong>: what the pseudo-inverse computes, and why it is needed.</li>
<li><strong>Cards L7.5 to L7.7</strong>: three circuits Lecture 6 could not handle (a dendritic filter, feedback, ON-OFF pairs). Each one only changes the sampling functions or the measurements.</li>
</ul>
<p><strong>The maths you need.</strong> Inner products and projections; spanning sets; least squares; convolution and the convolution theorem; the singular value decomposition (SVD).</p>
</div>
"""

CARDS = {
"card-L7-1": dict(
figs=[("l7-1-kernel", r"""a: a bandlimited stimulus and the sinc centred at $s = 205$ ms. b: their product. Its total signed area is 0.370, which is the stimulus's value at $s$. That is the reproducing property: reading a value is an inner product with a shifted sinc. Slides 48 and 49 (Lecture 6).""")],
words=[
(r"Inner product $\langle u, w\rangle$", r"$\int u(t)\,w(t)\,dt$: the dot product for signals. It is large when the two look alike."),
(r"Hilbert space $\Xi$", r"The bandlimited, finite-energy signals with this inner product: a vector space with lengths and angles."),
(r"Reproducing kernel", r"$g(s - t)$: the function whose inner product with any $u$ in $\Xi$ returns $u(s)$."),
(r"Convolution theorem", r"Convolution in time is multiplication of Fourier transforms."),
(r"Support of $\mathcal F u$", r"The set of frequencies the signal contains."),
]),
"card-L7-2": dict(
figs=[("l7-2-chi", r"""What one interval measures. a: for the ideal IAF, the $k$-th measurement is the inner product of $u$ with the interval's box (orange). That equals its inner product with the box passed through the low-pass filter, $\chi_k$ (blue, scaled). b: for the LIF the box carries the exponential weight (here with a short $RC$ so the weight is visible), and $\chi_k$ is that weighted box, low-passed. Low-passing moves the measuring function into the space of bandlimited signals without changing what it measures.""")],
words=[
(r"Sampling function $\chi_k$", r"The known function whose inner product with $u$ the $k$-th measurement reports."),
(r"Indicator $\mathbb 1_{[a,b]}$", r"1 on the interval $[a, b]$, 0 elsewhere."),
(r"Projection", r"$\langle u, \chi\rangle$ measures how much of $u$ lies along $\chi$."),
]),
"card-L7-3": dict(
figs=[("l7-3-G", r"""a: the decoder measures with the sampling functions $\chi_l$, fixed by the circuit, and builds with representation functions $\eta_k$, chosen by the decoder; here sincs at the interval midpoints. For an interval much shorter than the Nyquist period, $\chi_l$ and the sinc at its own midpoint are almost the same curve. b: each row of $G$, divided by its diagonal entry, plotted against $k - l$. Each measurement depends mostly on the few nearest coefficients, so $G$ is concentrated near its diagonal.""")],
words=[
(r"Representation functions $\eta_k$", r"The building blocks the decoder chooses; it writes $u = \sum_k c_k\eta_k$."),
(r"Span", r"All weighted sums of a set of functions. “The $\chi_k$ span $\Xi$” means every bandlimited signal is such a sum."),
(r"$G$ as a table", r"$[G]_{lk} = \langle\chi_l, \eta_k\rangle$: how much the $k$-th building block shows up in the $l$-th measurement."),
]),
"card-L7-4": dict(
figs=[("l7-4-svd", r"""The opener's 48×48 matrix $G$, with the spike times jittered by 20 µs to mimic measurement noise. a: its singular values. 26 of the 48 are above 10⁻²; the rest fall off a cliff to 10⁻¹⁷. The 0.4 s window holds only 24 Nyquist periods, so 48 coefficients are more than the measurements can determine, and $G$ is nearly singular. b: dividing by every singular value amplifies the noise along the tiny ones; the coefficients reach 10¹² and the error is 56%. Dropping singular values below 10⁻² gives an error of 0.7%. Inverting $G$ is not an option; the pseudo-inverse with a tolerance is the right tool.""")],
words=[
(r"Least-squares solution", r"The $c$ that makes the misfit $\|Gc - q\|$ as small as possible."),
(r"Normal equations", r"$G^TGc = G^Tq$: where the gradient of the squared misfit is zero."),
(r"SVD", r"$G = U\Sigma V^T$: rotate, scale along each axis by a singular value $\sigma_i$, rotate again."),
(r"Pseudo-inverse $G^+ = V\Sigma^+U^T$", r"Invert the nonzero $\sigma_i$ and set the rest to zero. It gives the shortest least-squares solution."),
(r"Tolerance", r"Treat singular values below a set fraction of the largest as zero, because dividing by them amplifies noise."),
(r"Condition number", r"$\sigma_{max}/\sigma_{min}$: how much the solution can magnify errors in $q$."),
]),
"card-L7-5": dict(
figs=[("l7-5-dendrite", r"""a: an alpha-function dendrite with a 4 ms time constant smooths and delays the stimulus before the IAF neuron sees it. b: from the 49 spikes, a decoder that knows $h$ uses the sampling functions $\tilde h * \chi_k$ and rebuilds $u$ itself: error 5×10⁻⁵. A decoder that ignores $h$ rebuilds what reached the soma, $v = h * u$, instead: error 76% against $u$. Slides 17 to 24.""")],
words=[
(r"Dendritic filter $h$", r"The linear filter between the input and the spike generator."),
(r"Time reversal $\tilde h$", r"$\tilde h(t) = h(-t)$. Moving a filter from one side of an inner product to the other reverses it in time."),
(r"Adjoint", r"The operator on the other side of the inner product: $\langle h * u, \chi\rangle = \langle u, \tilde h * \chi\rangle$."),
(r"Autocorrelation $h * \tilde h$", r"The filter convolved with its own reversal. It appears in $G$, and it is symmetric."),
(r"Causal", r"$h(t) = 0$ for $t < 0$: the output does not anticipate the input."),
]),
"card-L7-6": dict(
figs=[("l7-6-taf", r"""A thresholding neuron with feedback. It fires when $u$ minus its own decaying feedback reaches the threshold, here 0; each spike adds 0.5 to the feedback, which decays with a 2 ms time constant. a: its average rate is 104 spikes/s, well above the Nyquist rate of 60/s, but every spike falls where $u > 0$. While $u$ is negative it is silent, here for 66 ms. b: the decoder has nothing to go on in the gap and gets it badly wrong: error 104%. A mean rate above Nyquist is not enough if the spikes bunch up. Slides 27 to 36.""")],
words=[
(r"Feedback filter", r"Each spike subtracts a copy of a causal filter $h$ from the neuron's later input."),
(r"Thresholding-and-feedback (TAF) neuron", r"Fires when the input minus the feedback reaches a threshold. Its measurement is the stimulus value $u(t_k)$ itself."),
(r"Measurement with feedback", r"$q_k = \delta + \sum_{l<k} h(t_k - t_l)$. The reader can compute it, because it knows the past spike times."),
]),
"card-L7-7": dict(
figs=[("l7-7-onoff", r"""a: an ON neuron, as in card L7.6, and an OFF neuron that fires when $u$ plus its feedback falls to the threshold, so it covers the negative half: 46 and 62 spikes. b: decoded jointly, with both lists of measurements stacked into one system: error 0.3%, against 104% from the ON neuron alone. Slides 37 to 63.""")],
words=[
(r"ON and OFF neurons", r"One fires on the positive side of the stimulus, the other on the negative side."),
(r"Cross-feedback", r"One neuron's spikes feed back into the other's input."),
(r"Block matrix", r"$G$ split into four blocks, one per ordered pair of neurons."),
(r"AER (address-event representation)", r"ON and OFF share one integrator or one input and reset it on either kind of spike, as in silicon retinas."),
]),
}

OPENER_TERMS = []
