"""Standalone additions for guide 1, Lecture 5."""

OPENER = r"""
<div class="orient">
<h2>Before you start: where Lecture 5 fits</h2>
<p><strong>Where Lectures 2 to 4 left off.</strong> One neuron on its own: its input is a current or a signal, its output is a list of spike times, and for spike timing it can be replaced by an integrate-and-fire circuit.</p>
<p><strong>Lecture 5 connects neurons to each other.</strong> A chemical synapse turns the spikes of one neuron, the <em>presynaptic</em> one, into a current in the next, the <em>postsynaptic</em> one. Very little new modelling is needed:</p>
{FIG:l5-0-chain|The synapse as a chain of four stages. A presynaptic spike releases transmitter; the transmitter opens receptor channels; the open channels add one conductance branch to the postsynaptic membrane.}
<ul>
<li><strong>Card L5.1</strong> is biology to know, with no equations: what physically happens at a synapse, and the names of the molecules involved.</li>
<li><strong>Card L5.2</strong>: what decides whether a synapse excites or inhibits the postsynaptic cell.</li>
<li><strong>Card L5.3</strong>: the simplest description of the synaptic conductance after a spike, a fixed shape.</li>
<li><strong>Card L5.4</strong>: the same shape derived from transmitter-gated kinetics.</li>
<li><strong>Card L5.5</strong>: parameters for the main receptor types, and where NMDA's voltage dependence comes from.</li>
<li><strong>Card L5.6</strong>: two-stage kinetics, and why GABA-B responds only to bursts of spikes.</li>
</ul>
<p><strong>Voltage convention.</strong> The slides' synapse formulas use absolute voltage: rest is about −65 mV and $E_{AMPA} = 0$ mV. The Hodgkin-Huxley simulations in this guide put rest at 0 mV, so $V_{abs} = V - 65$ mV, and an AMPA synapse has $E_S = 65$ mV in that convention.</p>
<p><strong>The maths you need.</strong> Card L2.2 (the membrane as parallel branches) and card L2.3 (first-order gate kinetics). Also: the impulse response of two first-order filters in cascade, and the characteristic roots of a second-order linear differential equation.</p>
<p class="note">Part III of the lecture (slides 53 to 78) reviews Lectures 2 to 4; the earlier tabs cover it.</p>
</div>
"""

CARDS = {
"card-L5-1": dict(
lead="Question it answers.",
figs=[("l5-1-synapse", r"""A chemical synapse, with the synaptic protocol of slides 26 to 28 as numbered steps. The model in the following cards keeps three links of this chain: spike to transmitter concentration (steps 1 to 4), transmitter to open receptor channels (step 5), and open channels to current (step 6).""")],
words=[
(r"Presynaptic, postsynaptic", r"The neuron that sends the spike, and the neuron that receives its effect."),
(r"Synapse", r"A contact where one neuron passes a signal to another. An electrical synapse (gap junction) joins the two cells' insides directly. A chemical synapse converts electrical to chemical and back to electrical."),
(r"Vesicle", r"A small membrane bubble filled with transmitter molecules."),
(r"Neurotransmitter", r"The chemical messenger released into the cleft: glutamate, GABA, glycine, acetylcholine and others."),
(r"Receptor: ionotropic, metabotropic", r"A protein on the postsynaptic membrane that the transmitter binds to. Ionotropic receptors are themselves ion channels and open directly (fast). Metabotropic receptors act through a chain of chemical reactions inside the cell (slow)."),
(r"Exocytosis, endocytosis", r"A vesicle fuses with the membrane and releases its contents; afterwards the membrane is taken back in to make new vesicles."),
(r"Connectome", r"The wiring diagram: which neurons connect to which."),
]),
"card-L5-2": dict(
figs=[("l5-2-shunting", r"""Hodgkin-Huxley under a constant drive ($I = 10$ µA/cm²) that makes it fire every 14.3 ms, with a synaptic conductance of 1 mS/cm² switched on from 40 to 100 ms (shaded). Only the synapse's reversal potential $E_S$ differs between the panels. a: $E_S$ far above threshold: the cell fires faster, 7 spikes in the window instead of about 4, with smaller spikes. b: $E_S = 8$ mV is above rest, so the synapse depolarizes the cell, but it is below threshold, so it holds the voltage at 6.2 mV and the cell stops firing: shunting inhibition. c: $E_S$ below rest: the voltage sits at −2.5 mV and the cell is silent. Whether a synapse excites or inhibits depends on where $E_S$ is relative to the threshold, not relative to rest.""")],
words=[
(r"Synaptic reversal potential $E_S$", r"The voltage at which the synaptic current is zero. Opening the synapse pulls $V$ toward it."),
(r"Excitatory, inhibitory", r"A synapse is excitatory if it makes firing more likely ($E_S$ above the firing threshold) and inhibitory if it makes firing less likely ($E_S$ below it)."),
(r"Threshold $V_{th}$", r"The voltage above which a spike follows. It is a rule of thumb rather than a fixed number (card L2.4)."),
(r"Shunting inhibition", r"A synapse whose $E_S$ lies between rest and threshold. It depolarizes, yet it inhibits: it pins $V$ below threshold, and its extra conductance short-circuits the other inputs."),
(r"Weighted average", r"The new resting point is $\frac{g_{inp}E_{equiv} + g_{syn}E_S}{g_{inp} + g_{syn}}$: each battery counts in proportion to its conductance."),
(r"Open fraction $s$", r"The fraction of postsynaptic channels that are open, so $g_{syn} = \bar g_{syn}\,s$."),
]),
"card-L5-3": dict(
figs=[("l5-3-alpha", r"""a: the conductance after one spike, scaled to peak 1. A difference of exponentials with $\tau_1 = 5$ and $\tau_2 = 1$ ms rises quickly and decays slowly. The alpha function with $\tau = 2$ ms is the special case of equal time constants and has nearly the same shape. b: for a spike train the model is linear, so the conductance is the sum of one alpha per spike. Spikes close together pile up (temporal summation); an isolated spike gives a single bump. Slides 34 to 36.""")],
words=[
(r"Phenomenological model", r"A model chosen to reproduce a measured shape, without describing the mechanism that produces it."),
(r"Difference of exponentials", r"$e^{-t/\tau_1} - e^{-t/\tau_2}$ with $\tau_1 > \tau_2$: it rises with the short time constant and decays with the long one."),
(r"Alpha function", r"$\frac{t}{\tau}e^{1 - t/\tau}$, which peaks at 1 when $t = \tau$."),
(r"Normalization factor $B$", r"Chosen so that the peak conductance equals $g_{max}$."),
(r"Characteristic roots", r"For $g'' + ag' + bg = 0$, try $g = e^{rt}$. The roots of $r^2 + ar + b = 0$ are $-1/\tau_1$ and $-1/\tau_2$. A double root gives $t\,e^{-t/\tau}$."),
(r"Systems reading", r"Two first-order low-pass filters in cascade. The impulse response is a difference of exponentials; with equal time constants it becomes the alpha function."),
(r"Temporal summation", r"Responses to spikes that arrive close together add up."),
]),
"card-L5-4": dict(
figs=[("l5-4-kinetics", r"""One presynaptic Hodgkin-Huxley spike driving an AMPA synapse. a: the presynaptic voltage. b: the transmitter concentration $[NT] = 1/(1 + e^{-(V_{pre} - 2)/5})$ mM. It is near zero except while the spike is above about 0 mV, so the spike becomes a pulse about 1.2 ms wide at half height. c: the receptor gate obeys card L2.3's equation with $\alpha[NT]$ in place of $\alpha_n$. It rises toward its target while transmitter is present, peaks at 0.65, then decays at the rate $\beta = 0.19$ per ms once the transmitter has gone. Slides 41 and 43 show the same chain.""")],
words=[
(r"Transmitter concentration $[NT]$", r"In mM, set by the presynaptic voltage through a sigmoid."),
(r"Sigmoid", r"An S-shaped switch, $1/(1 + e^{-(V - E_{1/2})/\gamma})$: 0 well below $E_{1/2}$, 1 well above it. $\gamma$ sets how sharp the switch is."),
(r"Binding rate $\alpha$, unbinding rate $\beta$", r"The opening rate per unit transmitter concentration, and the closing rate."),
(r"Rectangular pulse approximation", r"Treat $[NT]$ as $[NT]_{max}$ for a time $T$ and zero afterwards. Then the gate is an exponential rise followed by an exponential decay."),
]),
"card-L5-5": dict(
figs=[("l5-5-receptors", r"""a: the gate after one presynaptic spike for three receptors, each scaled to its own peak, on a logarithmic time axis. All three rise during the brief transmitter pulse. AMPA and GABA-A decay within about 20 ms; NMDA lasts hundreds of milliseconds (decay time constant 152 ms), but its peak open fraction is only 0.08, against 0.65 for AMPA, because its binding rate is small. AMPA and GABA-A have almost the same time course; what separates them is the reversal potential, 0 mV for AMPA (excitatory) and about −75 mV for GABA-A (inhibitory). b: NMDA's magnesium block. At rest only 3% of NMDA channels are unblocked (2 mM Mg²⁺). The fraction rises steeply as the cell depolarizes and reaches one half at −9.4 mV (2 mM) or −20.5 mV (1 mM). So NMDA current needs transmitter and depolarization at the same time. Slides 42 to 50.""")],
words=[
(r"AMPA, NMDA, kainate", r"The three ionotropic glutamate receptors, named after drugs that activate them. Non-selective cation channels with reversal potential near 0 mV."),
(r"GABA-A", r"The ionotropic GABA receptor: a chloride channel with reversal potential between −81 and −60 mV, so inhibitory."),
(r"Magnesium block", r"At negative voltages Mg²⁺ ions sit in the NMDA channel's pore and block it. Depolarization pushes them out."),
(r"$G_{NMDA}(V)$", r"The fraction of NMDA channels not blocked by magnesium: a sigmoid in $V$."),
(r"Half-activation voltage $E_{1/2}$", r"The voltage at which $G_{NMDA} = 1/2$."),
(r"Coincidence detector", r"NMDA passes current only when presynaptic transmitter and postsynaptic depolarization occur together."),
]),
"card-L5-6": dict(
figs=[("l5-6-gabab", r"""GABA-B with the slides' rates. a: the second-stage signal $x_2$ (activated G-protein) after one spike and after 20 spikes at 100 Hz. One spike lifts it to 0.47; the burst piles it up to 4.2, past the half-activation level of 3.16. b: the channel activation $x_2^4/(x_2^4 + 100)$. One spike gives 0.0005, invisible at this scale; the burst gives 0.75, about 75 times what twenty separate spikes would add up to. The fourth power makes GABA-B ignore isolated spikes and respond to bursts. Slides 51 and 52.""")],
words=[
(r"Two-stage kinetics", r"The transmitter drives a first gate $x_1$, which drives a second variable $x_2$: two low-pass filters in cascade."),
(r"GABA-B", r"The metabotropic GABA receptor. It acts through G-proteins to open potassium channels: slow and inhibitory, with reversal potential between −105 and −90 mV."),
(r"G-protein", r"A messenger protein inside the cell that couples the receptor to the channel."),
(r"Hill function", r"$\frac{x^n}{x^n + \gamma}$: a soft threshold. A large power $n$ makes it steep, so small inputs do almost nothing."),
]),
}

OPENER_TERMS = []
