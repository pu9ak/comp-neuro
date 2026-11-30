"""Standalone additions for guide 1, Lecture 2. Math in $...$ is rendered with KaTeX at build time.

Each card gets: figures (after "Idea in plain words") and a "Words you need" box (before "Needs first").
Words entries are (term, definition); they also feed the Glossary tab.
"""

OPENER = r"""
<div class="orient">
<h2>Before you start: where Lecture 2 fits</h2>
<p>This course treats a neuron as a signal-processing device. The input is a continuous signal, a current injected into the cell. The output is a train of spikes, and the only thing about the spikes that carries information is <em>when</em> they happen, the spike times $t_k$. The question that runs through Lectures 2 to 7 is whether, and how, the input can be recovered from the spike times.</p>
{FIG:l2-0-course|The course in one picture. Lecture 2 builds the neuron; Lectures 3 and 4 show it can be swapped for a much simpler circuit without changing a single spike time; Lectures 6 and 7 run the pipeline backwards.}
<ul>
<li><strong>Lecture 2 (this tab)</strong> builds the device: the Hodgkin-Huxley model, an electrical circuit whose parts were measured on the squid giant axon.</li>
<li><strong>Lecture 3</strong> shows that when the input multiplies the neuron's dynamics, this four-variable model fires at exactly the same times as a one-equation circuit, the integrate-and-fire neuron. Two systems that turn every input into the same spike times are <em>I/O equivalent</em>.</li>
<li><strong>Lecture 4</strong> does the same, approximately, when the input is added to the current, using the phase response curve.</li>
<li><strong>Lecture 5</strong> adds synapses, which pass one neuron's spikes on to the next.</li>
<li><strong>Lectures 6 and 7</strong> (guide 2) recover the input from the spike times.</li>
</ul>
<p><strong>What Lecture 2 does.</strong> It answers three questions in order: why the membrane has a voltage at rest (cards L2.1 and L2.2), how ion channels turn a push on that voltage into a spike (L2.3 and L2.4), and why a steady push produces spikes that repeat with the same shape (L2.5).</p>
<p><strong>The biology you need, in five sentences.</strong> A neuron is a cell wrapped in a membrane about 7.5 nm thick that separates salt water inside from salt water outside. The two sides hold different concentrations of ions: more potassium (K⁺) inside, more sodium (Na⁺) outside, kept that way by ion pumps. Proteins in the membrane form <em>ion channels</em>, pores that each pass one species of ion and that open and close depending on the membrane voltage. The membrane voltage $V = V_{in} - V_{out}$ sits at about −70 mV at rest, inside negative. A spike, or <em>action potential</em>, is a brief jump of about 100 mV lasting a millisecond or two, with the same shape every time.</p>
<p><strong>The maths you need.</strong> Ohm's law and Kirchhoff's current law; a capacitor passes current $C\,dV/dt$; a first-order linear differential equation relaxes exponentially toward its target; a system's <em>state</em> is the vector of all its variables, and a solution traces a curve through that state space.</p>
<p><strong>Voltage convention.</strong> Card L2.1 uses absolute voltages (rest near −70 mV). From card L2.3 on, and in every plotted figure, voltage is measured from rest, which is the book's convention: rest is 0 mV, and $E_{Na} = 120$, $E_K = -12$, $E_L = 10.6$ mV (book §2.3, after eq. 2.6). Slides 52 and 53 write the same rate formulas in absolute millivolts, shifted by 71 mV.</p>
<p class="note">Figures in this guide are computed from the models, not copied from the slides. Each caption names the slides that show the same thing.</p>
</div>
"""

CARDS = {
"card-L2-1": dict(
figs=[("l2-1-membrane", r"""Potassium with the squid-axon concentrations from slide 24. Diffusion alone would carry K⁺ out of the cell. Each K⁺ that leaves takes a positive charge with it, so the inside goes negative and the field pulls K⁺ back. At $E_K$ the two fluxes cancel. Sodium is the mirror image: there is more outside, so its balance voltage is positive, $E_{Na} = 58\log_{10}(440/50) \approx +55$ mV. Slides 14 and 25 draw the same picture.""")],
words=[
(r"Ion, valence $z$", r"A charged atom. $z$ is its charge in units of the elementary charge: $+1$ for K⁺ and Na⁺, $+2$ for Ca²⁺, $-1$ for Cl⁻."),
(r"Concentration $[C]$", r"Amount of ions per volume, here in mM (millimoles per litre)."),
(r"Flux $J$", r"Number of ions crossing a unit area per unit time. Current density is flux times the charge each ion carries."),
(r"Diffusion (Fick's law)", r"Random thermal motion moves particles from high to low concentration, at a rate proportional to the concentration slope $\partial[C]/\partial x$."),
(r"Drift (Ohm's law for particles)", r"An electric field $E = -\partial V/\partial x$ pushes charged particles. The flux is proportional to the field, to the charge and to the number of particles present. The mobility $\mu$ is speed per unit field."),
(r"Einstein's relation", r"$D = kT\mu/e$ ties the diffusion constant to the mobility: both measure how hard the fluid resists an ion's motion."),
(r"Nernst (equilibrium, reversal) potential $E_i$", r"The membrane voltage at which ion $i$ carries no net current. On one side of it that ion's current flows in, on the other side out: the current reverses direction there."),
(r"Constants", r"$k$ Boltzmann, $e$ elementary charge, $N_A$ Avogadro, $F = N_Ae$ Faraday, $R = N_Ak$ gas constant, $T$ absolute temperature in kelvin."),
]),
"card-L2-2": dict(
figs=[("l2-2-circuit", r"""A patch of membrane as a circuit (slide 26). Each ion species is one branch: a conductance $g_i$ in series with a battery at its Nernst potential $E_i$. The membrane itself is the capacitor $C$, and the injected current $I$ is the input. All branches connect the same two nodes, so their currents add, and the three conductance-and-battery branches collapse into one. That collapse is the whole of this card.""")],
words=[
(r"Conductance $g$", r"The reciprocal of resistance, $g = 1/R$. For a membrane it is quoted per unit area, in mS/cm². A large $g$ means many open channels."),
(r"Driving force $V - E_i$", r"How far the voltage is from ion $i$'s balance point. The current through branch $i$ is $g_i(V - E_i)$, counted positive when it flows out of the cell."),
(r"Membrane capacitance $C$", r"A thin insulator between two conducting solutions is a capacitor, about 1 µF/cm². Charging it takes current $C\,dV/dt$."),
(r"Leak (L)", r"One voltage-independent branch that lumps together every current other than Na⁺ and K⁺."),
(r"Injected current $I$", r"Current delivered into the cell through an electrode. It is the neuron's input; $I > 0$ raises $V$."),
(r"Depolarize, hyperpolarize", r"Move $V$ up (toward positive), or down."),
(r"Systems reading", r"With constant conductances the membrane is a first-order RC low-pass filter with time constant $C/g_{inp}$, driven by $I$, settling at $E_{equiv} + I/g_{inp}$."),
]),
"card-L2-3": dict(
figs=[("l2-3-clamp", r"""Three voltage-clamp experiments, simulated with the potassium gate. Panel b is this card's result: with $V$ held fixed, $n$ is the step response of a first-order filter, rising exponentially from its resting value to $n_\infty(V_c)$. Panel c is what Hodgkin and Huxley could actually measure, the conductance $g_K = I_K/(V_c - E_K)$. It starts almost flat and then turns upward, an S-shape that a single exponential cannot make. Raising $n$ to the fourth power produces it, which is why the fit on slides 38–41 chose $a = 4$ (card L2.4). Slide 30 shows the same kind of traces."""),
      ("l2-3-gates", r"""Where each gate heads, and how fast, at each held voltage. These come from the book's rate formulas (eqs. 2.4–2.6) through $x_\infty = \alpha/(\alpha+\beta)$ and $\tau = 1/(\alpha+\beta)$. $m$ and $n$ open as $V$ rises; $h$ closes. $\tau_m$ never exceeds 0.5 ms, while $\tau_h$ reaches 8.6 ms and $\tau_n$ 5.8 ms: $m$ is fast, $h$ and $n$ are slow. That difference in speed is what makes a spike (card L2.4) and what justifies setting $m = m_\infty(V)$ (card L2.5). Slide 46 shows the same curves.""")],
words=[
(r"Gate, gating variable", r"Hodgkin and Huxley pictured each channel as having gates that are either open or closed. $n \in [0,1]$ is the fraction of K⁺ gates open in a large population, or equivalently the probability that one gate is open."),
(r"Rates $\alpha_n(V)$, $\beta_n(V)$", r"Per millisecond, the rate at which a closed gate opens and the rate at which an open gate closes. They depend on the voltage only."),
(r"Steady state $n_\infty(V)$, time constant $\tau_n(V)$", r"Where $n$ settles if $V$ is held at a value, and how fast it gets there: after one $\tau_n$ it has covered 63% of the distance."),
(r"Voltage clamp", r"A feedback amplifier that holds the membrane at a chosen voltage $V_c$ by injecting whatever current it takes. That current is the measurement. $V_h$ is the holding voltage before the step."),
(r"Systems reading", r"$\dot n = -(n - n_\infty)/\tau_n$ is a first-order low-pass filter whose input is $n_\infty(V)$. Under clamp its input is a step and its coefficients are constant, so the output is an exponential. Without the clamp, the filter's input and time constant both move with $V$, and $V$ moves with $n$: a nonlinear feedback loop."),
]),
"card-L2-4": dict(
figs=[("l2-4-spike", r"""A brief current pulse from rest, in the full model with the book's constants. A small kick (8 µA/cm² for 0.5 ms, which lifts $V$ by 4 mV) gives a bump that fades: a graded response. A kick of 30 µA/cm², lifting $V$ by 15 mV, crosses threshold and the model fires a full spike to 110 mV above rest. It then undershoots toward $E_K$ before recovering. Panel b is the mechanism in this card: $m$ jumps to nearly 1 within a millisecond, $h$ falls and $n$ rises over the next few milliseconds, and $n$ is still raised after the downstroke, which causes the undershoot. Slides 49 and 50 show the same.""")],
words=[
(r"Activation, inactivation", r"An activation gate opens as $V$ rises ($m$ for Na⁺, $n$ for K⁺). An inactivation gate closes as $V$ rises ($h$ for Na⁺). A sodium channel conducts only while its $m$ gates are open and its $h$ gate has not yet shut, hence the product $m^3h$."),
(r"Maximum conductance $\bar g$", r"Read “g-bar”: the conductance with every gate open, $\bar g_{Na} = 120$ and $\bar g_K = 36$ mS/cm²."),
(r"Action potential (spike)", r"An all-or-none response. Above threshold it has the same height and shape whatever the input, so the information is in when it happens."),
(r"Graded potential", r"A small response whose size follows the size of the input, and which fades away."),
(r"Threshold", r"The input size that separates graded responses from spikes. It is a property of the dynamics, not a parameter written in the equations."),
(r"Refractory period", r"The time after a spike during which another cannot be triggered, because $h$ is still low and the sodium channels are unavailable."),
(r"Input and output", r"The input is $I(t)$; the output is $V(t)$ only. The gates are internal state that no other neuron sees (slide 47)."),
]),
"card-L2-5": dict(
figs=[("l2-5-limitcycle", r"""Left: a linear oscillator remembers where it started, so a disturbance changes its amplitude for good. Right: the reduced model of this card, $m = m_\infty(V)$ and $h = 1 - n$, with a constant input $I = 10$ µA/cm². The dashed curve is where $dV/dt = 0$ and the dotted curve is where $dn/dt = 0$. They cross three times, and at this input all three crossings are unstable, so a bounded trajectory has nowhere to settle except a closed loop (Poincaré-Bendixson). A trajectory started at rest and one started inside the loop both end on the same loop, which takes 12.9 ms per lap. One lap is one spike: along the bottom edge $V$ shoots up (fast sodium), up the right edge near $E_{Na}$ potassium opens, along the top edge $V$ falls, and down the left edge near $E_K$ the gates recover. With $I = 0$ the crossing at rest is stable and the neuron stays silent. Slides 57–59 show the same picture for the 3D model and the Rinzel model; slide 58 does not give its $m_\infty$ and $R_\infty$, so the shapes differ in detail.""")],
words=[
(r"State, state space, phase plane", r"The state is the vector of all the variables, $(V, m, h, n)$, and a solution traces a curve through state space. With two variables the space is a plane, the phase plane, and you can draw it."),
(r"Trajectory (orbit)", r"The curve a solution traces, with time removed."),
(r"Nullcline (isocline)", r"The curve on which one variable's derivative is zero. Trajectories cross the $V$-nullcline vertically and the $n$-nullcline horizontally. Where nullclines cross, nothing changes: an equilibrium."),
(r"Equilibrium (fixed point)", r"A state where nothing changes, such as rest. It is stable if nearby trajectories return to it."),
(r"Periodic orbit, limit cycle", r"A closed trajectory. A limit cycle is an isolated one; it is stable if nearby trajectories spiral toward it."),
(r"Tonic spiking", r"Firing repeatedly under a constant input."),
(r"Structurally stable", r"The behaviour survives a small change to the equations. A linear oscillator is not: any damping kills it."),
(r"Rinzel model", r"The two-variable reduction, in which one recovery variable $R$ stands for both $n$ and $1 - h$."),
]),
}

# Course-level terms for the Glossary that are introduced in the opener.
OPENER_TERMS = [
(r"Spike time $t_k$", r"The time of the $k$-th spike. In this course, spike times are the neuron's whole output.", "L2 opener"),
(r"I/O equivalent", r"Two systems are I/O equivalent if every input produces the same spike times in both. Lecture 3 proves it for Hodgkin-Huxley with multiplicative input and the integrate-and-fire neuron.", "L2 opener; L3.5"),
(r"Integrate-and-fire neuron", r"A one-equation circuit: integrate the input until a threshold is reached, emit a spike, reset. The simple stand-in for Hodgkin-Huxley in Lectures 3 and 4.", "L2 opener; L3.5, L4.2"),
]

START_NOTE = r"""<p class="note"><strong>Reading without the slides.</strong> The Lecture 2 tab now stands on its own: it opens with where the lecture fits in the course, and every card has a picture and a “Words you need” box. All terms are collected in the Glossary tab. The Lecture 3–5 tabs still assume you have the slides: open the slide range named in each card's grey line.</p>"""
