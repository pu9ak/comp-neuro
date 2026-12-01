"""Standalone additions for guide 1, Lecture 3."""

OPENER = r"""
<div class="orient">
<h2>Before you start: where Lecture 3 fits</h2>
<p><strong>Where Lecture 2 left off.</strong> The Hodgkin-Huxley neuron is a membrane capacitor in parallel with sodium and potassium conductances whose values depend on gates, and the gates depend on the voltage. Under a constant input current its state goes round a closed loop, the limit cycle, and every lap is one spike.</p>
<p><strong>Lecture 3 has two halves that do not depend on each other.</strong></p>
<ul>
<li><strong>Part I (cards L3.1 to L3.3): what kind of circuit element is an ion channel?</strong> Its conductance depends on its gates, and the gates depend on the voltage's past. So a channel is a resistor with memory, a <em>memristor</em>, the fourth basic circuit element after the resistor, capacitor and inductor. The consequence: you cannot get a channel's current from the voltage at the same instant. You need the voltage's history.</li>
<li><strong>Part II (cards L3.4 and L3.5): the result the rest of the course stands on.</strong> Feed the input into the neuron by multiplying its whole set of equations by $b + u(t)$. Then the four-variable Hodgkin-Huxley neuron fires at exactly the times a one-equation integrate-and-fire neuron would. As far as spike times go, a nonlinear oscillator becomes an integrator plus a threshold.</li>
</ul>
{FIG:l3-0-blocks|The two systems Part II proves equivalent. In both, the input plus a bias $b$ drives an integrator. In the Hodgkin-Huxley version it sets how fast the state moves round its fixed loop; in the integrate-and-fire version it is integrated directly and compared with a threshold. Slides 58, 64 and 67 draw the same diagrams.}
<p><strong>Why the equivalence matters.</strong> An integrate-and-fire neuron's spike times are linear measurements of its input: each pair of spikes tells you the integral of $u$ between them (the t-transform, card L3.5). Lectures 6 and 7 recover $u$ from those measurements. So once Hodgkin-Huxley is shown to be equivalent, everything later applies to it.</p>
<p><strong>What "multiplicative coupling" means.</strong> In Lecture 2 the input was a current added to the voltage equation alone. Here the current $I$ is held constant, and its only job is to put the neuron on its loop. The signal instead multiplies all four equations, so it acts as a knob on the neuron's internal clock, like the control voltage of a voltage-controlled oscillator. This is a modelling choice that makes the mathematics exact. Lecture 4 returns to the realistic additive input and gets an approximate version of the same result.</p>
<p><strong>The maths you need.</strong> From Lecture 2: the Hodgkin-Huxley equations and the limit cycle. New: the chain rule for a function of a function, $\frac{d}{dt}x(\sigma(t)) = \dot x(\sigma(t))\,\dot\sigma(t)$; the uniqueness of solutions, meaning two solutions of the same differential equation that start at the same state are the same solution; and, for Part I, solving a quadratic.</p>
</div>
"""

CARDS = {
"card-L3-1": dict(
figs=[("l3-1-quartet", r"""Circuit theory's four variables. Two pairs are tied by definition (dashed): current is the rate of change of charge, voltage the rate of change of flux. Three pairs are tied by the familiar elements. The flux-charge pair had no element until Chua (1971) named the memristor, $d\varphi = M\,dq$. Flux here is just the running integral of voltage; no magnetic field is involved. Slides 18 and 19."""),
      ("l3-1-kloops", r"""The potassium channel as a memristor, simulated. The voltage across the channel, $u = V - E_K$, is driven as a sine wave and the current $I_K = \bar g_K n^4 u$ is plotted against it. Every loop passes through the origin, because with no voltage there is no current whatever the gate is doing. This pinched loop is the memristor's fingerprint; an ordinary resistor would trace one straight line. As the drive gets faster, the gate $n$ (time constant a few ms) cannot follow, so it stays nearly constant and the loop collapses toward a line. Slides 42 to 48 explore the same channel with other inputs.""")],
words=[
(r"Memristor", r"A two-terminal element whose resistance depends on how much charge has passed through it: $v = M(q)\,i$. If $M$ is constant it is an ordinary resistor."),
(r"Memconductance (memristive system)", r"The general form: $i = G(x)\,u$, with an internal state $x$ that obeys $\dot x = f(x, u)$. A voltage-gated channel is one, with its gates as the state."),
(r"Charge $q$, flux $\varphi$", r"The running integrals $q = \int i\,dt$ and $\varphi = \int v\,dt$."),
(r"Pinched hysteresis loop", r"The current-voltage curve of a memristor under a periodic drive: a loop, because the element has memory, that passes through the origin, because no voltage means no current."),
(r"HP device: $w$, $D$, $R_{ON}$, $R_{OFF}$", r"A thin film of thickness $D$. A layer of width $w$ is doped and conducts well; the rest does not. Fully doped it has resistance $R_{ON}$, undoped $R_{OFF}$. Current pushes the boundary $w$ back and forth."),
(r"Dopant mobility $\mu$", r"How fast the doped boundary moves for a given current: $dw/dt = \mu R_{ON}\,i/D$."),
]),
"card-L3-2": dict(
figs=[("l3-2-memristor", r"""Slide example I, computed from this card's closed form: $r = 160$, $x(0) = 0.1$, $\beta = 0.01$, $u = \sin\pi t$. Left: current against voltage is a pinched loop, so there is no function $i = g(u)$. Right: the same run plotted as flux against charge is a single curve, traced out and back each period. That is the card's message: in the $q$-$\varphi$ variables a memristor is as simple as a resistor is in $v$-$i$. Slides 29 to 31 show the same plots.""")],
words=[
(r"State $x \in [0,1]$", r"The fraction of the device in its low-resistance condition."),
(r"Resistance ratio $r$", r"Off-to-on ratio. Units are scaled so the on-resistance is 1, so $M$ runs from $r$ (at $x = 0$) down to 1 (at $x = 1$)."),
(r"Switching charge $\beta$", r"The charge that moves the state from one end to the other: $x$ changes by $q/\beta$."),
(r"Initial resistance $M_0$", r"$M$ at the start, $M(x(0))$."),
(r"Functional", r"A quantity that depends on a whole function rather than on one value of it. Here $i(t)$ depends on $u$ through $\int_0^t u$, not just on $u(t)$."),
(r"Why the flux bounds", r"$M$ can only lie between 1 and $r$. The bounds on $\varphi$ say the same thing in terms of flux."),
]),
"card-L3-3": dict(
figs=[("l3-3-window", r"""Left: the window factor that multiplies $dx/dt$. It is 1 in the middle and 0 at both ends, so the state slows and stops as it reaches a boundary. A larger $n$ gives a flatter top: the device behaves ideally until it is very close to a boundary. Right: an input too large for the ideal memristor, $1.2\sin\pi t$, which is card L3.2's failure case. Without a window the resistance falls through its smallest possible value, 1, toward 0, and the current grows without bound (the simulation stops at $t = 0.75$). With the $n = 10$ window the resistance levels off at 1. Slides 39 to 41.""")],
words=[
(r"Hard switching", r"A real device's state cannot leave $[0,1]$. When it reaches an end it stays there until the input reverses."),
(r"Window function", r"A factor multiplying the state equation that is zero at the boundaries, so the state cannot cross them."),
(r"Partial fractions", r"$\frac{1}{x(1-x)} = \frac{1}{x} + \frac{1}{1-x}$, the step that makes the $n = 1$ case integrable."),
(r"Logit", r"$\ln\frac{x}{1-x}$, the inverse of the S-shaped logistic function. So with the $n = 1$ window the state follows an S-curve in the charge."),
]),
"card-L3-4": dict(
figs=[("l3-4-timechange", r"""Full Hodgkin-Huxley model with constant $I = 10$ µA/cm², which alone fires every 14.3 ms. a: the signal $u(t) = 0.6\sin(2\pi t/50)$ plus bias $b = 1$ multiplies all four equations. b: with the input, the neuron fires more often while the gain is above 1 and less often while it is below; the spikes are squeezed and stretched in time. c: plot the driven voltage against its own clock, $\sigma(t) = bt + \int_0^t u$, and it falls exactly on the undriven trace; the largest difference is 5×10⁻⁷ mV. That is the lemma: same path, warped clock. Slides 59 and 60 show the same with the Rinzel model.""")],
words=[
(r"Velocity field", r"The right-hand side $f(x, I)$ of $\dot x = f(x, I)$. At every state it gives the direction and speed of motion. Multiplying it by a positive number changes the speed, not the direction."),
(r"Multiplicative coupling", r"The input multiplies the whole velocity field, $\dot y = (b + u(t))\,f(y, I)$, instead of adding a current to the voltage equation."),
(r"Bias $b$", r"A constant gain. With $u = 0$ and $b = 1$ the neuron runs at its natural speed."),
(r"Time change $\sigma(t)$", r"A new clock, $\sigma(t) = bt + \int_0^t u(s)\,ds$, that runs fast when $b + u$ is large and slow when it is small."),
(r"Unit-input neuron", r"The same neuron with $b + u = 1$. It is the reference: its spike times $\delta_k$ define everything that follows."),
(r"Uniqueness of solutions", r"For a smooth $f$, one starting state gives exactly one solution. Two solutions that start together stay together."),
(r"Systems reading", r"Frequency modulation. The input sets the instantaneous rate of a fixed oscillator, and the phase is the integral of the rate: a voltage-controlled oscillator."),
]),
"card-L3-5": dict(
figs=[("l3-5-iaf", r"""The same run as card L3.4. a: the driven Hodgkin-Huxley neuron, with spikes at the voltage peaks. b: an integrate-and-fire neuron with the same input and bias. It integrates $b + u$ from its last spike and fires when the integral reaches the threshold $\delta_{k+1} - \delta_k$, which is the gap between the unit-input neuron's spikes: here its period, 14.3 ms. The first threshold is shorter because the run starts partway round the loop. Grey lines mark the Hodgkin-Huxley spike times. All 9 integrate-and-fire spikes fall on them, to within 0.002 ms, the spacing at which the peaks were located. Slide 68 shows the same.""")],
words=[
(r"Integrate-and-fire (IAF) neuron", r"Integrate the input plus bias; when the integral reaches a threshold, emit a spike and reset the integral to zero. “Ideal” means nothing leaks out of the integrator."),
(r"Spike times $\delta_k$, trigger times $t_k$", r"$\delta_k$ are the voltage peaks of the unit-input neuron; $t_k$ are the voltage peaks of the driven neuron."),
(r"Threshold sequence $\delta_{k+1} - \delta_k$", r"The IAF threshold changes from spike to spike and equals the unit-input neuron's interspike interval. Once the neuron is on its limit cycle, that is the constant period."),
(r"t-transform", r"The equations $\int_{t_k}^{t_{k+1}} u\,ds = \delta_{k+1} - \delta_k - b(t_{k+1} - t_k)$. Each pair of spikes gives one number, the integral of the input over the interval: a linear measurement of $u$. That is why an IAF neuron is called a sampler, and why decoding (Lectures 6 and 7) is a linear problem."),
(r"Condition $|u| \le c < b$", r"The gain $b + u$ stays positive, so the clock never stops or runs backwards."),
(r"Intermediate value theorem", r"A continuous function that starts below a level and ends above it crosses the level somewhere."),
]),
}

OPENER_TERMS = []
