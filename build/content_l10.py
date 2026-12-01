"""Standalone additions for guide 4, Lecture 10."""

OPENER = r"""
<div class="orient">
<h2>Before you start: where Lecture 10 fits</h2>
<p><strong>Where guide 3 left off.</strong> A known circuit (filters plus IAF neurons) encodes an unknown stimulus, and a population decoder recovers it from the spike times.</p>
<p><strong>Lecture 10 turns the problem around.</strong> Now the experimenter chooses the stimulus, so it is known, and the neuron's dendritic filter is the unknown. Convolution commutes, $u * h = h * u$: the neuron cannot tell which of the two is “the signal” and which is “the filter”. So identifying a filter is the same mathematics as decoding a signal, with the roles swapped, and every tool from Lectures 6 to 8 carries over.</p>
{FIG:l10-0-duality|Encoding and identification side by side. The circuit is the same; only which part is unknown (dashed box) changes.}
<ul>
<li><strong>Card L10.1</strong>: the experimental setting, the fruit fly brain (biology to know).</li>
<li><strong>Card L10.2</strong>: what is known and unknown, and the spaces involved.</li>
<li><strong>Card L10.3</strong>: which part of the filter a bandlimited experiment can identify at all.</li>
<li><strong>Card L10.4</strong>: each spike interval as a projection of the filter.</li>
<li><strong>Card L10.5</strong>: identifying the filter from one recording.</li>
<li><strong>Card L10.6</strong>: the channel identification machine: several stimuli for a slow neuron.</li>
</ul>
<p><strong>The maths you need.</strong> Guide 2 (the t-transform, the reproducing kernel, the general decoder, the pseudo-inverse) and guide 3's population decoder. Convolution is commutative and associative.</p>
</div>
"""

CARDS = {
"card-L10-1": dict(
lead="Question it answers.",
figs=[("l10-1-lpu", r"""A sketch of a few of the fly's local processing units (LPUs). Odour enters the antennal lobe, which projects to the mushroom body and the lateral horn; light enters the medulla, which reaches the central complex through other units. Each LPU is a neuropil with its own local neurons; long-range projection neurons connect them. The identification methods of Lectures 10 and 11 are built to characterize the filters inside such circuits, from recordings like those on slides 30 and 31.""")],
words=[
(r"Drosophila", r"The fruit fly: observable sensory systems, measurable behaviour, a small brain, and the best genetic toolkit."),
(r"Neuropil", r"A dense tangle of axon terminals, dendrites and glia where synapses form."),
(r"Local processing unit (LPU)", r"A model of one neuropil: local neurons confined to it, connected to other LPUs by projection neurons."),
(r"Olfactory sensory neuron", r"A neuron that responds to odour; the slides' motivating recording is one such neuron's spikes under a measured odour concentration."),
]),
"card-L10-2": dict(
lead="Question it answers.",
figs=[("l10-2-iopair", r"""One input/output (I/O) pair, the raw material of identification. a: the stimulus, which the experimenter chose. b: the current after the unknown filter, which nobody observes. c: the spike times, which are recorded. The task is to find the filter from (a) and (c) alone.""")],
words=[
(r"Neural encoding", r"Circuit known, output known: find the input."),
(r"Functional identification", r"Input known, output known: find the circuit's unknown parts."),
(r"Channel identification machine (CIM)", r"An algorithm that identifies the filter in a [filter]-[spiking neuron] circuit."),
(r"I/O pair $(u, \mathbb T)$", r"A stimulus and the spike train it produced."),
(r"Filter space $\mathcal H$", r"Filters that are BIBO stable and have finite memory: $h$ is zero outside $[T_1, T_2]$."),
(r"Linearly independent stimuli", r"No combination of time-shifted copies cancels out. Shifts count because a shifted stimulus gives no new information to a time-invariant circuit."),
]),
"card-L10-3": dict(
figs=[("l10-3-projection", r"""a: a test filter with energy at 30 Hz, and its projection $\mathcal Ph = h * g$ onto the 25 Hz band (labelled Ph). They look very different; the projection differs from $h$ by 145%. b: driven by a bandlimited stimulus, both give the same current (to 0.5% in this numerical sketch; exactly equal in theory, and the guide's check I1 finds 2×10⁻¹⁶). A bandlimited stimulus never probes the filter outside the band, so $\mathcal Ph$ is all that any such experiment can identify.""")],
words=[
(r"Projection $\mathcal P h$", r"$h * g$: the filter followed by an ideal low-pass filter. Its in-band part."),
(r"Conditional I/O equivalence", r"Two circuits are I/O equivalent for stimuli in $\Xi$ if every such stimulus gives the same spikes in both."),
(r"Duality", r"$u * \mathcal Ph = \mathcal Ph * u$: identifying a filter is decoding a signal through a known filter."),
]),
"card-L10-4": dict(
figs=[("l10-2-iopair", r"""The same I/O pair. Each interval between two consecutive spikes in (c) gives one number, $q_k = C\delta - b(t_{k+1} - t_k)$, the integral of the unseen current (b) over that interval. The card rewrites that number as an inner product of the unknown filter with a function built from the known stimulus (a): a window convolved with the time-reversed stimulus.""")],
words=[
(r"Involution $\tilde u$", r"$\tilde u(t) = u(-t)$: the stimulus reversed in time."),
(r"Sampling function $\phi_k$", r"$\mathbb 1_{[t_k, t_{k+1}]} * \tilde u$: what the $k$-th interval measures about the filter. The stimulus plays the role the filter played in Lecture 7."),
]),
"card-L10-5": dict(
figs=[("l10-5-identify", r"""Identifying the filter from one 0.6 s recording. a: the neuron fires 100 times a second, twice the Nyquist rate of 50 for a 25 Hz band. The 58 measurements recover $\mathcal Ph$ with error 3×10⁻³. b: the same stimulus with the neuron firing 25 times a second gives 13 measurements, too few, and the result is wrong: error 88%. Shading marks where the filter has no support.""")],
words=[
(r"Window corollary", r"Shift a window's worth of spike times so the sinc centres land on $[T_1, T_2]$, where the filter lives."),
(r"Average firing rate $b/C\delta$", r"Over a long time $u * h$ averages to zero, so the neuron fires at about $b/C\delta$ per second. Identification from one recording needs this above the Nyquist rate."),
(r"Unknown neuron parameters", r"Divide by $b$: the method then identifies $\mathcal P(h/b)$ for an equivalent neuron with bias 1."),
]),
"card-L10-6": dict(
figs=[("l10-6-cim", r"""The channel identification machine for a neuron firing at 25 spikes/s, half the Nyquist rate. a: the error against the number of stimuli: 88% with one, 2.3% with two (the pooled rate now reaches Nyquist), and 0.6% with five. b: the filter identified from five trials. Each trial acts like one more neuron in a population measuring the same unknown $\mathcal Ph$ through its own known “filter” $u^i$: Lecture 8 with the roles swapped. Slides 48 to 61.""")],
words=[
(r"Multiple trials", r"Repeating the experiment with different stimuli. Each trial contributes its own block of rows to $G$."),
(r"SIMO TEM, read backwards", r"$N$ trials are like $N$ neurons with known filters $u^i$ encoding one unknown signal $\mathcal Ph$."),
(r"One input, many windows", r"Chop one long recording into non-overlapping windows and treat each as a separate trial."),
]),
}

OPENER_TERMS = []
