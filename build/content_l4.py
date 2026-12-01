"""Standalone additions for guide 1, Lecture 4."""

OPENER = r"""
<div class="orient">
<h2>Before you start: where Lecture 4 fits</h2>
<p><strong>Where Lecture 3 left off.</strong> With multiplicative input, Hodgkin-Huxley fires at exactly the same times as an integrate-and-fire neuron, because the input only changes how fast the state moves round its fixed loop.</p>
<p><strong>Lecture 4 does three things.</strong></p>
<ul>
<li><strong>Card L4.1</strong> adds feedback to that result. If the sign of the input flips after every spike, the equivalent circuit is the asynchronous sigma-delta modulator (ASDM), an integrator that ramps up and down between two thresholds.</li>
<li><strong>Cards L4.2 to L4.5</strong> return to ordinary additive input: a current added to the voltage equation. Now the input can push the state off its loop (picture below), so Lecture 3's argument no longer applies directly. The tool that replaces it is the <em>phase response curve</em>: how far a kick at a given point of the cycle moves the next spike. Everything is worked out exactly on the leaky integrate-and-fire (LIF) neuron, whose state is a single number, so a kick can only ever be a shift along its one curve.</li>
<li><strong>Card L4.6</strong> puts it together. A neuron with additive input is replaced by a project-integrate-and-fire (PIF) neuron, which weights the input by the neuron's sensitivity before integrating. That is exact for the LIF and a first-order approximation for Hodgkin-Huxley.</li>
</ul>
{FIG:l4-0-phase|The difference between Lectures 3 and 4. Multiplicative input (left) can only change how fast the state moves along the loop, which is why Lecture 3's result is exact. An additive kick (right) moves the state off the loop. The loop attracts it back, but it rejoins further along, or further back, than it would otherwise have been: a phase shift. Lecture 4 keeps only that phase shift and ignores the excursion. That is exact when the state is one number (the LIF) and approximate otherwise (Hodgkin-Huxley). Slides 25 to 27 show the Hodgkin-Huxley version.}
<p><strong>Four words that are easy to mix up.</strong> <em>Phase</em>: where the neuron is in its cycle, measured as the time since the last spike. <em>PRC</em>: how much earlier the next spike comes after one kick of a given size at a given phase. <em>iPRC</em>: the PRC per unit kick, for very small kicks, a sensitivity. <em>PSP</em>: the shift accumulated so far under a continuous input.</p>
<p><strong>The maths you need.</strong> The step response of an RC circuit; the integrating factor for a first-order linear differential equation; logarithms; the series $-\ln(1 - x) = x + x^2/2 + \dots$; and the Dirac delta $\delta(t - \theta)$ as an instantaneous kick. (In this lecture $\delta$ without an argument is a threshold.)</p>
</div>
"""

CARDS = {
"card-L4-1": dict(
figs=[("l4-1-asdmblock", r"""The ASDM (slide 18). The integrator's input is $u - z$. While $z = -b$ the integrator climbs; when it reaches $+\delta$ the Schmitt trigger flips $z$ to $+b$, and the integrator falls until it reaches $-\delta$, where $z$ flips back."""),
      ("l4-1-asdm", r"""A simulated ASDM with $b = 1$, $\delta = 5$ and $u = 0.5\sin(2\pi t/60)$. With no input each ramp would take $2\delta/b = 10$ ms. During a climb the integrator moves at rate $u + b$, during a fall at $u - b$, so a positive input shortens the climbs and lengthens the falls, and a negative input does the reverse. So the trigger times carry the input: the intervals here range from 7 to 17 ms. Slides 17 to 22 build the same circuit.""")],
words=[
(r"Feedback", r"The neuron's own output is sent back into its input. Here the sign of the input flips after every spike: $z(t) = (-1)^k$."),
(r"ASDM", r"Asynchronous sigma-delta modulator: an integrator and a Schmitt trigger in a feedback loop. Asynchronous means it switches whenever a threshold is hit, not on a clock."),
(r"Schmitt trigger", r"A comparator with two thresholds, $\pm\delta$, and outputs $\pm b$. Which threshold applies depends on its current output (hysteresis), so it does not chatter."),
(r"Trigger times", r"The times at which $z$ flips. They are the ASDM's output, as spike times are a neuron's."),
]),
"card-L4-2": dict(
figs=[("l4-2-lifblock", r"""The LIF neuron (slide 28). The input current drives a resistor and a capacitor in parallel; a comparator emits a spike and discharges the capacitor when $V$ reaches $\delta$. Without the resistor ($R = \infty$) this is the ideal IAF of Lecture 3."""),
      ("l4-2-lif", r"""The slides' parameters: $R = 5$, $C = 0.01$, $\delta = 4$, so $RC = 50$ ms. With $b = 1$ the capacitor charges toward $Rb = 5$, crosses the threshold after $RC\ln\frac{Rb}{Rb-\delta} = 80.5$ ms, resets, and climbs the same curve again. With $b = 0.7$ it heads toward $Rb = 3.5$, which is below the threshold, so it never fires.""")],
words=[
(r"Leak", r"The resistor in parallel with the capacitor. Charge leaks away through it, so old input counts for less than new input."),
(r"Leaky integrate-and-fire (LIF) neuron", r"An RC circuit plus a threshold and a reset."),
(r"Time constant $RC$", r"How fast the leak forgets: after a time $RC$, an old contribution has decayed to 37% of its size."),
(r"Integrating factor", r"Multiply $\dot V + V/RC = i/C$ by $e^{t/RC}$; the left side becomes $\frac{d}{dt}(Ve^{t/RC})$, which integrates directly."),
(r"Systems reading", r"$V(t) = \frac1C\int e^{-(t-s)/RC}\,i(s)\,ds$ is a convolution: the input passed through the RC filter, whose impulse response is $\frac1Ce^{-t/RC}$. A spike is the filter output crossing a level."),
(r"Orbit $V^o(t)$", r"The voltage under the bias alone, $Rb(1 - e^{-t/RC})$, between resets. It plays the role of the limit cycle."),
(r"Firing condition $Rb > \delta$", r"The voltage the bias alone would settle at must be above the threshold."),
]),
"card-L4-3": dict(
figs=[("l4-3-prc", r"""Left: the LIF orbit, and the trajectory after a kick of $v = 0.5$ at $\theta = 30$ ms. After the kick the trajectory is exactly the orbit shifted 10.1 ms to the left, so the spike comes 10.1 ms early: that is the PRC at this $\theta$ and $v$. Right: the PRC against kick time for three kick sizes. Late kicks move the spike more, because an early kick has longer to leak away before the threshold. Each curve stops at a dot, the last kick time before the kick would lift $V$ straight over the threshold and fire the neuron at once. That is why the condition needs $V^o(\theta) + v < \delta$. Slides 32 to 36.""")],
words=[
(r"Phase $\theta$", r"Where the neuron is in its cycle, measured as the time since the last spike, $0 \le \theta < T$."),
(r"Kick", r"A current impulse $Cv\,\delta(t - \theta)$: charge $Cv$ delivered all at once, which raises $V$ by $v$."),
(r"PRC (phase response curve)", r"$\mathrm{PRC}(\theta, b, v) = T - T'$: how much earlier the next spike comes after a kick of size $v$ at phase $\theta$. Positive means advanced."),
(r"Superposition", r"The RC filter is linear, so the response to bias plus kick is the response to the bias plus the response to the kick."),
(r"Winfree's method", r"Measure the PRC directly: kick the neuron at each phase and time the next spike (slides 32 to 34)."),
]),
"card-L4-4": dict(
figs=[("l4-4-psp", r"""The phase shift process for the LIF with a stimulus $u = 0.3\sin(2\pi t/30)$ switched on at the last spike. b: $\tau(t)$ from the card's formula, a running total that rises while the stimulus pushes up and falls while it pulls down. The circles are separate simulations: apply the stimulus up to the cut time, then the bias alone, and measure how early the spike comes. They agree with the formula to 0.0001 ms. Slides 39 to 41.""")],
words=[
(r"PSP (phase shift process) $\tau(t, b)$", r"The spike advance you would get if the stimulus stopped at time $t$ after the last spike and only the bias acted from then on: the stimulus's effect so far."),
(r"Weighted input $U(t)$", r"$\int_0^t u(s + t_k)\,e^{s/RC}\,ds$: the stimulus weighted by $e^{s/RC}$, so late input counts more, for the same reason as in the PRC."),
(r"Sifting property", r"$\int f(s)\,\delta(s - \theta)\,ds = f(\theta)$. It turns the PSP of a single impulse into the PRC."),
]),
"card-L4-5": dict(
figs=[("l4-5-iprc", r"""Left: for the LIF, dividing the PRC by the kick size and shrinking the kick converges to the iPRC $\psi = (C/b)e^{\theta/RC}$ (black). At $v = 0.1$ the curve is almost on it; at $v = 0.5$ it sits visibly above, which is the $v^2$ term. Right: the Hodgkin-Huxley iPRC at $I = 10$ µA/cm², measured by Winfree's method: kick $V$ by 0.2 mV at each phase and see how far the following spikes move. For the first few milliseconds after a spike a kick does almost nothing, because the neuron is refractory. Around 8 ms an upward kick delays the next spike (−0.20 ms per mV), and around 11 ms, shortly before the next spike, it advances it most (+0.42 ms per mV). The LIF's iPRC is never negative; Hodgkin-Huxley's is. Slides 37, 38, 45 and 46 show measured curves.""")],
words=[
(r"iPRC (infinitesimal PRC) $\psi(\theta, b)$", r"The slope of the PRC against kick size, at zero: $\mathrm{PRC} \approx \psi(\theta)\,v$ for small $v$. Units: time per volt. It is a sensitivity."),
(r"$O(v^2)$", r"Terms that shrink at least as fast as $v^2$. For small $v$ they are negligible next to the linear term."),
(r"Malkin's theorem, adjoint equation", r"For a neuron with several state variables, $\psi$ is a row vector, one sensitivity per variable, and it solves $\dot\psi = -A^T\psi$ along the cycle. This computes the iPRC without kicking anything."),
(r"Jacobian $A$", r"The matrix of partial derivatives $\partial f_i/\partial x_j$: the dynamics linearized around each point of the cycle."),
(r"Normalization $\psi^T f = 1$", r"Moving along the orbit for a time $dt$ displaces the state by $f\,dt$, and that must count as a phase change of exactly $dt$."),
(r"Systems reading", r"$\frac{d\tau}{dt} = \psi\,u/C$: the phase is a running integral of the input passed through a time-varying gain $\psi$. Ignoring the $\tau$ inside $\psi$, that is a linear time-varying system."),
]),
"card-L4-6": dict(
figs=[("l4-6-pifblock", r"""The reduced PIF neuron (slide 56). Compared with Lecture 3's IAF there is one extra block. Before integrating, the input is multiplied by the iPRC read off at the time since the last spike, so input that arrives while the neuron is sensitive counts more. The 1 is the clock running at its natural rate, and the threshold is the natural period."""),
      ("l4-6-pif", r"""Hodgkin-Huxley ($I = 10$ µA/cm², natural period 14.3 ms) with an additive input $u = A\sin(2\pi t/50)$ mV/ms. Each spike is predicted by the reduced PIF from the previous actual spike, using the iPRC of card L4.5. a: at $A = 0.5$ the input moves the spikes by 0.20 ms on average, and the PIF predicts them to within 0.011 ms. b: at $A = 3$ the spikes move by 2.5 ms on average and the prediction is off by 1.5 ms. Near 85 ms the input pushes the state far enough off its loop that a spike is skipped altogether, which no phase model can produce. The approximation is good while the input is small. Slide 57 makes the same comparison.""")],
words=[
(r"Additive coupling", r"The input is added to the voltage equation only: $\dot y = f(y, I) + [u(t), 0, 0, 0]^T$. This is how a real injected current enters."),
(r"PIF (project-integrate-and-fire) neuron", r"Project the input onto the iPRC, integrate, and fire at the threshold. “Project” because $\psi$ picks out the part of a kick that changes the phase."),
(r"Reduced PIF", r"The PIF with $\psi(s - t_k)$ in place of $\psi(s - t_k + \tau)$. Valid when the accumulated shift is small."),
(r"Phase reduction", r"Describing an oscillator by its phase alone. Exact for a one-variable neuron; for Hodgkin-Huxley it ignores how far the state is off its loop."),
(r"First-order approximation", r"Correct up to terms of order $u^2$. The neglected terms grow faster than the effect being predicted, so large inputs break it."),
]),
}

OPENER_TERMS = []
