"""Standalone additions for guide 2, Lecture 6."""

OPENER = r"""
<div class="orient">
<h2>Before you start: where Lecture 6 fits</h2>
<p><strong>Where guide 1 left off.</strong> For spike timing, a neuron behaves like an integrate-and-fire circuit: exactly when the input multiplies its dynamics, approximately (the PIF neuron) when the input is an added current. Its spike times obey the t-transform: each pair of consecutive spikes tells you the integral of the input between them.</p>
<p><strong>Lecture 6 runs that backwards.</strong> Given only the spike times and the neuron's parameters, rebuild the input. It does this for six devices: the ideal IAF neuron (cards L6.2 and L6.3), the leaky IAF neuron (L6.4), Hodgkin-Huxley (L6.5), the ASDM (L6.6), and irregular sampling and FM (L6.7). The answer always has the same form. Write the input as a weighted sum of sinc functions; turn each interspike interval into one linear equation for the weights; solve. It works when the spikes come faster than the Nyquist rate.</p>
{FIG:l6-0-encdec|The whole lecture in one experiment. A 30 Hz bandlimited stimulus drives an ideal IAF neuron. The decoder sees only the 49 spike times (b) and the neuron's parameters, and rebuilds the stimulus (a) with a relative error of 3×10⁻⁷. Near the ends of the recording (shaded) each instant is constrained by spikes on one side only, so the error is measured between them.}
<p><strong>Bandlimited signals and the Nyquist rate.</strong> A signal is bandlimited to $\Omega$ (in rad/s) if it contains no frequencies above $\Omega$. Such a signal is completely determined by samples taken every $\pi/\Omega$ seconds, the Nyquist period, so it has $\Omega/\pi$ degrees of freedom per second, the Nyquist rate. In this guide's figures $\Omega = 2\pi\cdot 30$ rad/s (30 Hz), so the Nyquist period is 16.7 ms.</p>
<p><strong>The maths you need.</strong> From guide 1: the IAF and LIF neurons, the ASDM, the PIF neuron and the t-transform. New: the sinc function and the ideal low-pass filter (card L6.1), and solving a linear system $Gc = q$ in the least-squares sense with the pseudo-inverse $G^+$, which card L7.4 explains.</p>
</div>
"""

CARDS = {
"card-L6-1": dict(
figs=[("l6-1-sinc", r"""a: the ideal low-pass filter's impulse response, the sinc. It is zero at every multiple of the Nyquist period $\pi/\Omega$ (16.7 ms at 30 Hz) except the centre. b: any bandlimited signal is a sum of such sincs, one per Nyquist-rate sample, each scaled by that sample's value (dots). That is why a bandlimited signal has only $\Omega/\pi$ degrees of freedom per second, and why every decoder in this guide builds the stimulus out of sincs.""")],
words=[
(r"Time encoding machine (TEM)", r"Any device that turns a signal into a sequence of times, with known equations linking the two. A neuron is one."),
(r"Time decoding machine (TDM)", r"The algorithm that rebuilds the signal from the times."),
(r"Bandlimited, bandwidth $\Omega$", r"No frequency content above $\Omega$ rad/s, which is $\Omega/2\pi$ Hz."),
(r"Ideal low-pass filter, sinc $g(t)$", r"Passes every frequency up to $\Omega$ unchanged and removes the rest. Its impulse response is $g(t) = \frac{\sin\Omega t}{\pi t}$. A bandlimited signal passes through unchanged: $u * g = u$."),
(r"Nyquist rate, Nyquist period", r"$\Omega/\pi$ samples per second; one sample every $\pi/\Omega$ seconds."),
(r"Perfect recovery", r"Rebuilding the stimulus exactly from the spike times alone."),
]),
"card-L6-2": dict(
figs=[("l6-2-iaf", r"""The opener's neuron and stimulus: $b = 1$, $\kappa\delta = 8$ ms, $|u| \le 0.4$. a: the stimulus stays within $\pm c$. b: the integrator climbs faster while $u$ is positive and slower while it is negative, and fires each time it reaches $\kappa\delta$. c: every interval lies between $\kappa\delta/(b+c) = 5.7$ ms and $\kappa\delta/(b-c) = 13.3$ ms (here 5.7 to 10.9 ms). The upper bound is below the Nyquist period, so the spikes are always denser than Nyquist. Slides 14 to 16.""")],
words=[
(r"Integrator constant $\kappa$", r"The integrator computes $\frac1\kappa\int(u + b)$. Only the product $\kappa\delta$ matters."),
(r"Measurement $q_k$", r"The number $\kappa\delta - b(t_{k+1} - t_k)$. The reader computes it from the spike times, and it equals $\int_{t_k}^{t_{k+1}} u$."),
(r"Amplitude bound $c$", r"The stimulus never exceeds $c$ in size, and $c < b$, so the integrator always climbs."),
]),
"card-L6-3": dict(
figs=[("l6-3-recovery", r"""Decoding the opener's spikes, and a failure. a: every interval is shorter than the Nyquist period, so the 49 measurements pin the stimulus down: error 3×10⁻⁷. Ticks mark the spike times. b: with the threshold raised about three times, the neuron fires only 15 times and the intervals exceed the Nyquist period. Many stimuli now fit the same measurements, and the decoder returns the one with the smallest coefficients: error 61%. Slides 17 to 21.""")],
words=[
(r"Midpoint $s_k$", r"The centre of the $k$-th interspike interval, where the $k$-th sinc is placed."),
(r"Coefficients $c_k$", r"The unknown weights of the sincs."),
(r"Matrix $G$", r"$[G]_{lk}$ is the integral of the $k$-th sinc over the $l$-th interval: what the $l$-th measurement would be if $u$ were just the $k$-th sinc."),
(r"Linear system $Gc = q$", r"One equation per interval, one unknown per sinc."),
(r"Pseudo-inverse $G^+$", r"Solves $Gc = q$ in the least-squares sense even when $G$ is not invertible (card L7.4)."),
(r"Systems reading", r"The decoder feeds impulses of size $c_k$ at times $s_k$ into the ideal low-pass filter; its output is $\hat u$."),
]),
"card-L6-4": dict(
figs=[("l6-4-lif", r"""a: inside one interval, the ideal IAF weights all of the stimulus equally; the leaky neuron weights early input less, because it has partly leaked away by the time of the spike. Here $RC = 100$ ms, so the effect is mild. b: the same stimulus encoded by this LIF neuron (49 spikes). Decoded with the LIF's own weighted measurements, the error is 0.4%. Decoded as if the neuron were an ideal IAF, it is 28%: the leak has to be in the decoder. Slides 22 to 27.""")],
words=[
(r"Weighted measurement", r"$\int_{t_k}^{t_{k+1}} u(s)\,e^{-(t_{k+1} - s)/RC}\,ds$: an integral of $u$ with an exponential weight that favours recent input."),
(r"Reset value $y_0$", r"The voltage just after a spike, usually 0."),
(r"Recovery ratio $r$", r"$r = RC\ln[1 + \varepsilon]\,\Omega/\pi$: the longest possible interval measured in Nyquist periods. Recovery needs $r < 1$."),
]),
"card-L6-5": dict(
figs=[("l6-5-hh", r"""The tonically firing Hodgkin-Huxley neuron of guide 1 ($I = 10$ µA/cm², period 14.3 ms) with a small 12 Hz stimulus added to $dV/dt$. The decoder treats the spikes as if they came from the PIF neuron, using the iPRC measured in guide 1, card L4.5: $q_l = T - (t_{l+1} - t_l)$, with $\psi$ as the weight inside $G$. The error is 12%: a good estimate, not a perfect recovery, because the PIF matches Hodgkin-Huxley only to first order. Slides 31 to 34.""")],
words=[
(r"Estimate $\hat u$", r"The decoder's output when the encoder's equations are only approximately right."),
(r"iPRC as a weight", r"In the PIF t-transform $\psi$ plays the part the exponential played for the LIF: it says how much input at each phase counts."),
(r"Period $T(I)$", r"The interspike interval of the neuron with no stimulus."),
]),
"card-L6-6": dict(
figs=[("l6-6-asdm", r"""The ASDM of guide 1, card L4.1 ($b = 1$, thresholds $\pm\kappa\delta$ with $\kappa\delta = 4$ ms) used as an encoder. a: its output flips 49 times. b: decoded with the alternating-sign measurements, the error is 2×10⁻³. If the reader starts the sign pattern on the wrong trigger time, every measurement changes sign and the decoder returns $-u$ (dashed). Slides 35 to 40.""")],
words=[
(r"Trigger times", r"The times at which the ASDM's output $z$ flips: its spike times."),
(r"Parity", r"Which trigger times are “even”. The reader must know it to get the signs $(-1)^k$ right."),
]),
"card-L6-7": dict(
figs=[("l6-7-fm", r"""FM is an IAF neuron. a: a 120 Hz carrier whose phase is pushed by the stimulus, $y = \sin(\omega t + \eta\int u)$, with its zero crossings marked. b: an IAF neuron with $b = \omega/\eta$ and $\kappa\delta = \pi/\eta$, fed the same stimulus. Its 24 spikes fall on the 24 zero crossings, to within 1 µs. So FM zero crossings can be decoded exactly like spikes. Slides 44 to 46.""")],
words=[
(r"Irregular amplitude sampling (IAS)", r"The reader gets the values $u(s_k)$ at known, unevenly spaced times."),
(r"Frequency modulation (FM)", r"A carrier whose instantaneous frequency is $\omega + \eta u(t)$, so its phase is $\omega t + \eta\int u$."),
(r"Zero crossings", r"The times at which the FM signal passes through 0: one every half cycle of the phase."),
(r"Transpose", r"IAS and IAF use the same matrix with rows and columns swapped (card L7.3)."),
]),
}

OPENER_TERMS = []
