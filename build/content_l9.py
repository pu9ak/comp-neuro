"""Standalone additions for guide 3, Lecture 9."""

OPENER = r"""
<div class="orient">
<h2>Before you start: where Lecture 9 fits</h2>
<p><strong>Where Lecture 8 left off.</strong> A population of filtered IAF neurons encodes one sound; one decoder, with a block matrix, recovers it once the population fires faster than Nyquist in total.</p>
<p><strong>Lecture 9 does the same for vision.</strong> The stimulus is now a video $u(x, y, t)$. Each neuron's filter is a receptive field that collapses the video, over space and time, to one time signal. The decoder does not change: projections in, block matrix, pseudo-inverse. One requirement is new. Space is not bandlimited, so the receptive fields must be numerous and varied enough to span the spatial patterns in the scene; temporal Nyquist alone is no longer enough.</p>
{FIG:l9-0-bank|The video encoder: the same population structure as Lecture 8, with receptive fields in place of audio filters. Each field turns the whole video into one time signal for its neuron.}
<ul>
<li><strong>Card L9.1</strong>: the visual pathway and receptive fields (biology to know).</li>
<li><strong>Card L9.2</strong>: the space of videos.</li>
<li><strong>Card L9.3</strong>: what one neuron measures about the whole video.</li>
<li><strong>Card L9.4</strong>: recovering the video, and why enough fields matter.</li>
<li><strong>Card L9.5</strong>: building hundreds of fields from one formula (Gabor, difference of Gaussians).</li>
<li><strong>Card L9.6</strong>: complex cells, whose fields are nonlinear (know only).</li>
</ul>
<p><strong>The maths you need.</strong> Lecture 8's population decoder; convolution in time with a filter that also depends on position; the Fourier transform of a Gaussian; translation, scaling and rotation of a function of two variables.</p>
</div>
"""

CARDS = {
"card-L9-1": dict(
figs=[("l9-1-centresurround", r"""A centre-surround receptive field, the type found in retinal ganglion cells and the LGN. a: seen from above, a disc where light excites the cell (blue) inside a ring where light inhibits it (orange). b: cross-sections. An ON-centre cell responds to a light spot on a dark background; an OFF-centre cell, with the signs reversed, to a dark spot on a light background. Slides 14 to 23.""")],
words=[
(r"Visual pathway", r"Retina, then lateral geniculate nucleus (LGN, in the thalamus), then primary visual cortex (V1), then V2, V4 and IT."),
(r"Retinal ganglion cells (RGCs)", r"The retina's output neurons and the only retinal cells that spike; everything before them is graded."),
(r"Receptive field", r"The region of visual space that can drive a neuron. The spatio-temporal receptive field adds how the response evolves in time."),
(r"Centre-surround, ON and OFF", r"A field with a central region and an opposing ring. ON-centre: light in the centre excites. OFF-centre: dark in the centre excites."),
(r"Simple and complex cells", r"V1 cells. Simple cells have separate light and dark subregions, so they respond to bars and edges in predictable places; complex cells do not (card L9.6)."),
(r"Dendritic stimulus processor", r"The model's name for the receptive field $h^i(x, y, t)$: everything from the photoreceptors up to neuron $i$'s dendrites."),
]),
"card-L9-2": dict(
figs=[("l9-2-video", r"""A six-pixel video, the guide's test case. a: each pixel's brightness over time is a 40 Hz bandlimited signal: the temporal side is the familiar setting of Lectures 6 to 8. b: a single frame is just a list of values across space, with no bandwidth limit, which is why space needs a different condition (card L9.4).""")],
words=[
(r"Video space $\mathcal H$", r"Functions $u(x, y, t)$ whose time course at every point is bandlimited and whose every frame has finite energy."),
(r"Inner product of videos", r"$\int u\,w\,dx\,dy\,dt$: the same idea as for signals, with space added."),
(r"Pixel, frame", r"One point of space followed through time; one instant seen across all of space."),
]),
"card-L9-3": dict(
figs=[("l9-3-phi", r"""For a separable receptive field, one neuron's sampling function factors into space times time. a: the spatial field $\gamma(x)$, here a Gabor profile in one spatial dimension. b: the temporal window $\chi_k(t)$ for one interspike interval (shaded). c: their product $\phi_k(x, t)$: a blob that is localized in time around the interval and patterned in space like the field. Each interval measures the inner product of the video with this blob. Slides 26 to 31.""")],
words=[
(r"Space-time filter $h^i(x, y, t)$", r"Weights the video over space and time: $v^i(t) = \int\!\!\int\!\!\int h^i(x, y, s)\,u(x, y, t - s)\,dx\,dy\,ds$."),
(r"Time reversal only", r"$\tilde h^i(x, y, t) = h^i(x, y, -t)$. Space is integrated, not convolved, so it is not reversed."),
(r"Separable field", r"$h^i(x, y, t) = \gamma^i(x, y)\,\delta(t)$: an instantaneous weighted sum of the frame."),
]),
"card-L9-4": dict(
figs=[("l9-4-video", r"""Recovering the six-pixel video from random separable receptive fields; three of the six pixels are shown. Recovery needs at least $6 \times 80 = 480$ measurements per second in total. a: 12 fields, 630 spikes/s: error 1×10⁻⁵. b: 3 fields firing even faster in total, 685 spikes/s, still miss by 73%. Three spatial fields span only a three-dimensional slice of the six-pixel space, and no number of spikes can recover a pattern outside that slice. Slides 39 to 43.""")],
words=[
(r"Span of the fields", r"All weighted sums of the spatial fields $\gamma^j$. Only spatial patterns inside it can be recovered."),
(r"Spike-time or midpoint centres", r"The representation functions can be centred on spike times $t_k$ or interval midpoints $s_k$; both work (card L7.3: the decoder chooses)."),
(r"Gram matrix $\langle\gamma^i, \gamma^j\rangle$", r"The inner products between spatial fields. For separable fields it multiplies each block of $G$."),
]),
"card-L9-5": dict(
figs=[("l9-5-gabor", r"""a to c: one Gabor “mother” field and two of its children, made by rotating and dilating it; contours show where light excites (blue) or inhibits (orange). A whole bank of V1-like fields is generated this way. The Gabor has zero mean, so it ignores uniform brightness. d: a cross-section of the difference of Gaussians with the slides' parameters ($\sigma_c = 7\sigma_s$, $d = 0.9$). The narrow Gaussian is subtracted with a large weight, so the centre is negative: this is an OFF-centre field. Slides 32 to 38.""")],
words=[
(r"Gabor function", r"A plane wave under a Gaussian window: it responds to edges at one orientation and one scale."),
(r"Difference of Gaussians (DoG)", r"A narrow Gaussian minus a wide one, or the reverse: the centre-surround shape."),
(r"Translation, dilation, rotation", r"$\tau_{(x_0, y_0)}$ moves a field, $D_\alpha$ rescales it while keeping its energy, $R_\theta$ turns it."),
(r"Zero mean (no DC response)", r"The field's weights sum to zero, so uniform changes in brightness produce no response."),
]),
"card-L9-6": dict(
figs=[("l9-6-complex", r"""Why a complex cell needs two filters. a: an even and an odd Gabor field (90° apart) watching a drifting grating. Each output oscillates, because each depends on where the grating's stripes are. b: square each output and add. The sum is constant: the cell reports that a grating of this orientation and scale is present, wherever it is. That is the complex cell's characteristic position invariance. Slides 44 to 46.""")],
words=[
(r"Quadrature pair", r"Two filters 90° out of phase, like sine and cosine."),
(r"Second-order kernel $h_2$", r"A filter acting on products $u(t_1)u(t_2)$. In terms of the “squared stimulus” the model is linear again."),
(r"Position invariance", r"The same response wherever the pattern sits inside the field."),
]),
}

OPENER_TERMS = []
