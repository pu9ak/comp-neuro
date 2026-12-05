"""December 2026 additions to guides 1 and 2, from the course's interactive textbook (BMEBW4020-2026)
and book chapters 4 and 6:

  guide 2: new card L6.8 (threshold-insensitive decoding, book §6.6); card L6.5 gains conditional iPRCs;
           card L6.7 gains the Lebesgue amplitude sampler.
  guide 1: card L4.6 gains the iPRC's dependence on the bias current and dT/dI = -int psi.

Starts from the committed guides (git HEAD), so re-running never inserts twice.
Usage:  NODE_PATH=/path/to/node_modules python3 additions_g12.py
(run verify_additions.py > _out/verify_additions_output.txt and figs_additions.py first)
"""
import html, os, re, subprocess
from htmltools import Math, figure, words_box, table, deriv, disp, add_glossary

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
OUTPUT = open(os.path.join(HERE, "_out", "verify_additions_output.txt")).read()
CODE = open(os.path.join(HERE, "verify_additions.py")).read()


def base(n):
    s = subprocess.run(["git", "show", f"HEAD:guide-{n}.html"], cwd=SITE, capture_output=True, text=True, check=True).stdout
    if "Added December 2026" in s:
        raise SystemExit(f"guide-{n}.html at HEAD already contains the additions; check out the commit before them to rebuild")
    return s


def insert(page, anchor, text, after=True, count=1):
    assert page.count(anchor) == count, (anchor[:80], page.count(anchor))
    i = page.index(anchor) + (len(anchor) if after else 0)
    return page[:i] + text + page[i:]


def within(page, start_anchor, end_anchor, old, new):
    """Replace `old` once, inside the region from start_anchor to the next end_anchor."""
    i = page.index(start_anchor); j = page.index(end_anchor, i)
    seg = page[i:j]
    assert seg.count(old) == 1, (old[:60], seg.count(old))
    return page[:i] + seg.replace(old, new) + page[j:]


def lines(prefixes):
    keep = [l for l in OUTPUT.splitlines() if any(l.startswith(f"[PASS] {p}") or l.startswith(f"[FAIL] {p}") for p in prefixes)]
    return html.escape("\n".join(keep))


TEXTBOOK = "the course's interactive textbook (repository BMEBW4020-2026)"

# =====================================================================================  GUIDE 2
M2 = Math()
g2 = base(2)

start_add = r"""<h2>Added in December 2026</h2>
<p>From """ + TEXTBOOK + r""" and book chapter 6, after comparing them with this guide. 15 more checks (R1–R8, L1–L3, H1–H3) are at the end of the Verification tab, with their code.</p>
""" + table(["Item", "Tag", "Card"], [
    ["Compensation principle; δ-insensitive decoders for the IAF, LIF and ASDM (book §6.6, Lemmas 18–19)", "PROVE", "L6.8 (new)"],
    ["Unknown threshold = rescaled stimulus: $(u, \\kappa\\delta)$ and $((1+\\varepsilon)u + \\varepsilon b, (1+\\varepsilon)\\kappa\\delta)$ fire the same spikes", "PROVE", "L6.8"],
    ["Conditional iPRCs: one operating point and iPRC per interval (textbook ch. 6, “HHN mountain”)", "KNOW (checked)", "L6.5"],
    ["Lebesgue amplitude sampler: level crossings as irregular samples (slide 42; book §6.7.1)", "DEFINITION", "L6.7"],
]) + r"""<p><strong>A problem in the book.</strong> Lemma 19 (§6.6.1) writes the δ-insensitive decoder with a square, invertible $B$. Then $B^{-1}(BGB^{-1})^+Bq = G^+q$, the ordinary decoder. The last entry of $Bq$ is $-q_n$, which still contains δ (check R3). The decoder that really avoids δ keeps only the $n-1$ difference rows. For the IAF and LIF it then recovers $u$ only up to the scale-and-offset family of card L6.8; for the ASDM it is exact. The book's Figures 6.19–6.20 show near-perfect δ-insensitive recovery for the IAF and LIF, which this ambiguity rules out without one extra piece of information.</p>
<p><strong>Coverage.</strong> “Decode when the threshold is not known” (HW3's required reading names §6.6 and the compensation principle): card L6.8. “Where do irregular amplitude samples come from?”: card L6.7.</p>
"""
g2 = insert(g2, "Two slide errors and several unstated conditions are listed below.</p>\n",
            "<p class=\"note\"><strong>Added December 2026</strong> from " + TEXTBOOK + ": card L6.8 (decoding without the threshold), conditional iPRCs in card L6.5, and the Lebesgue amplitude sampler in card L6.7. See “Added in December 2026” below.</p>\n")
g2 = g2.replace("<p><strong>Not covered here.</strong> The book's robust, threshold-insensitive decoders (§6.6, the compensation principle) and pulse position modulation (§6.7.3), which are in the chapters but not on these slides.",
                "<p><strong>Not covered here.</strong> Pulse position modulation (§6.7.3), which is in the chapter but not on these slides. (The robust, threshold-insensitive decoders of §6.6 are now card L6.8.)", 1)
assert "now card L6.8" in g2
g2 = insert(g2, "<h2>Not verified</h2>", M2.collect(start_add), after=False)

L68 = dict(
    words=[("Compensation principle", "Subtracting consecutive t-transforms: the threshold, the same constant in every equation, cancels (book Lemma 18)."),
           ("δ-insensitive decoder", "A decoder that uses only combinations of measurements in which δ cancels: differences (IAF, LIF) or sums (ASDM) of consecutive ones."),
           ("Difference matrix $D$", "The $(n-1)\\times n$ matrix with rows $(\\dots, -1, 1, \\dots)$, so that $[Dq]_k = q_{k+1} - q_k$; for the ASDM the rows are $(\\dots, 1, 1, \\dots)$."),
           ("Scale ambiguity", "For the IAF and LIF, the spikes of $u$ with threshold $\\kappa\\delta$ are those of $(1+\\varepsilon)u + \\varepsilon b$ with threshold $(1+\\varepsilon)\\kappa\\delta$: an unknown threshold hides the stimulus's scale and offset."),
           ("Threshold jitter", "A threshold that changes from spike to spike; it does not cancel in differences.")])
card68 = r"""<article class="card" id="card-L6-8"><header><span class="cid">L6.8</span><h3>Decoding without knowing the threshold: the compensation principle</h3><span class="chip PROVE">PROVE</span><p class="meta">book §6.6 (Appendix I), Lemmas 18–19, Remark 23 · not on the slides; HW3's required reading · textbook notebook ch. 6, “Threshold Sensitive Decoding” · checks R1–R8 · added December 2026</p></header><p><strong>Question it answers.</strong> Can a reader decode the spikes if it does not know the neuron's threshold δ?</p>
<p><strong>Idea in plain words.</strong> The threshold appears in every t-transform as the same constant. Subtract consecutive equations (add them for the ASDM, whose signs alternate) and it cancels: the compensation principle. For the ASDM that is the whole story, and its spikes decode exactly without δ. For the IAF and LIF there is a catch. An unknown threshold is indistinguishable from a rescaled stimulus: scale the integrator's whole input and its threshold by the same factor, and the spikes come at exactly the same times. The differences therefore fix $u$ only up to a scale and an offset, and one more number is needed to pin it.</p>""" + figure("a-insensitive", r"""Guide 2's stimulus (30 Hz, $|u| \le 0.4$) and neurons. a: the ordinary IAF decoder told a threshold 10% too high is off by 59%. The IAF difference decoder needs no threshold but returns $0.79u - 0.21$, a rescaled and shifted copy (the family below with $\varepsilon = -0.21$). The ASDM's δ-free decoder (dotted) is exact. b: the ordinary decoder's error against the error in the assumed $\kappa\delta$; the dotted line is the ASDM's δ-free error, $2\times10^{-7}$.""") + words_box([(t, d) for t, d in L68["words"]]) + r"""
<p><strong>Needs first.</strong> Cards L6.2 (IAF t-transform), L6.3 (recovery), L6.4 (LIF), L6.6 (ASDM).</p>
<p><strong>Formal statement.</strong> Compensation principle (Lemma 18), for an ideal IAF with bias $b$:</p>
""" + disp(r"\int_{t_{l+1}}^{t_{l+2}}u(s)\,ds - \int_{t_l}^{t_{l+1}}u(s)\,ds = -b\big[(t_{l+2}-t_{l+1}) - (t_{l+1}-t_l)\big].") + r"""<p>δ-free decoders: $c = (DG)^+(Dq)$, where $D$ takes differences (IAF, LIF) or sums (ASDM) of consecutive rows, and $Dq$ contains no δ:</p>
""" + disp(r"\text{IAF: } -b(\Delta_{k+1} - \Delta_k),\qquad \text{LIF: } RCb\big[e^{-\Delta_{k+1}/RC} - e^{-\Delta_k/RC}\big],\qquad \text{ASDM: } (-1)^kb(\Delta_{k+1} - \Delta_k),\qquad \Delta_k = t_{k+1} - t_k.") + r"""<p>Ambiguity (IAF and LIF): for every $\varepsilon &gt; -1$, the pairs $(u,\ \kappa\delta)$ and $\big((1+\varepsilon)u + \varepsilon b,\ (1+\varepsilon)\kappa\delta\big)$ produce the same spike times. The ASDM has no such family.</p>
""" + deriv([
    ("$\\int_{t_k}^{t_{k+1}}u = \\kappa\\delta - b\\Delta_k$ for every $k$", "card L6.2"),
    ("Subtract equation $k$ from equation $k+1$: $\\kappa\\delta$ cancels, giving Lemma 18", "algebra"),
    ("In matrix form $DGc = Dq$, and $Dq$ uses only $b$ and the spike times", "definition of $D$; card L6.3"),
    ("LIF: $q_k = C(\\delta - bR) + RCb\\,e^{-\\Delta_k/RC}$, so $q_{k+1} - q_k = RCb[e^{-\\Delta_{k+1}/RC} - e^{-\\Delta_k/RC}]$", "card L6.4 with $y(t_k) = 0$; algebra"),
    ("ASDM: $q_k = (-1)^k[2\\kappa\\delta - b\\Delta_k]$, so $q_{k+1} + q_k = (-1)^kb(\\Delta_{k+1} - \\Delta_k)$", "card L6.6; algebra"),
    ("If $\\frac1\\kappa\\int(b + u) = \\delta$ on every interval, then $\\frac1\\kappa\\int(b + u') = (1+\\varepsilon)\\delta$ for $b + u' = (1+\\varepsilon)(b + u)$; the LIF's integrator is linear too", "algebra: scale the whole integrator input"),
    ("So the spikes, and every combination of measurements, cannot tell $u$ from $u' = (1+\\varepsilon)u + \\varepsilon b$; the differences fix $u$ only up to $\\varepsilon$", "step 6"),
    ("ASDM: its integrator input is $u - z$ with $z = \\pm b$. Rescaling would need $z' = (1+\\varepsilon)z - \\varepsilon u$, which is not a $\\pm b$ square wave, so there is no family and the sums determine $u$", "definition of the ASDM (card L6.6)"),
]) + r"""<p><strong>Fixing the scale (IAF, LIF).</strong> One extra number is enough. For example, a stretch with no stimulus: the free-running interval is $\kappa\delta/b$, which is the threshold itself (the parameter-identification step of the Lectures 10–11 guide, card L10.5).</p>
<p><strong>Lemma 19 as printed.</strong> With a square, invertible $B$, $B^{-1}(BGB^{-1})^+Bq = G^+q$ is the ordinary decoder, and the last entry of $Bq$ is $-q_n$, which contains δ. Only the $n-1$ difference rows are δ-free (check R3).</p>
<p><strong>Check.</strong> R1: Lemma 18 holds to $4\times10^{-16}$. R2: the ordinary decoder with $\kappa\delta$ 10% too high: 59% error. R3: Lemma 19 as printed gives the same 59%. R4: the rescaled pair ($\varepsilon = 0.1$) fires the same 147 spikes to $3\times10^{-15}$ s. R5: the IAF difference decoder returns $0.794u - 0.206$, i.e. $\varepsilon = -0.21$, with residual $4\times10^{-7}$. R6: the LIF difference decoder returns the member $\varepsilon = -1$ (all signal lost). R7: the ASDM's δ-free decoder: error $2\times10^{-7}$.</p>
<p><strong>If an assumption is dropped.</strong> A threshold that changes from spike to spike does not cancel (R8: ASDM with 5% jitter, error 23%). $b$ must be known, since it multiplies every difference. For the IAF and LIF, without one extra number the scale stays unknown.</p>
</article>"""
anchor = '</article></section>\n<section class="view" id="pass1-l7">'
assert g2.count(anchor) == 1
g2 = g2.replace(anchor, "</article>" + M2.collect(card68) + anchor[len("</article>"):], 1)

# card L6.5: conditional iPRCs
add65_words = [("Operating point $\\hat I_k$", "The constant current whose limit cycle has period equal to the observed interval $t_{k+1} - t_k$."),
               ("Conditional iPRC", "The iPRC of the limit cycle at the interval's own operating point, rather than at the bias."),
               ("Period curve $T(I)$", "The neuron's period as a function of constant current; it falls as $I$ rises, so it can be inverted.")]
add65 = r"""<p><strong>Beyond one iPRC</strong> (added December 2026, from the textbook's chapter 6 notebook, “HHN Mountain” and “Conditional PIF”). The error has two sources, and both come from using one limit cycle for every interval. The stimulus moves the neuron's operating point, so its period (the PIF's threshold) and its iPRC change from interval to interval; guide 1, card L4.6, shows the family. The fix is a conditional PIF: give each interval its own operating current and iPRC, and read the current off the interval itself. The interval's length is the period of the limit cycle at some current $\hat I_k = T^{-1}(t_{k+1} - t_k)$. Around that cycle the interval has zero phase shift, $\int_{t_k}^{t_{k+1}}\psi(s - t_k; \hat I_k)\,[I_b + u(s) - \hat I_k]\,ds = T(\hat I_k) - (t_{k+1} - t_k) = 0$, which is one linear measurement per interval:</p>
""" + disp(r"\int_{t_k}^{t_{k+1}}\psi(s - t_k;\hat I_k)\,u(s)\,ds = (\hat I_k - I_b)\int_0^{t_{k+1}-t_k}\psi(t;\hat I_k)\,dt,\qquad \hat I_k = T^{-1}(t_{k+1} - t_k).") + r"""<p>It is the same decoder as above, with a different weight in each row of $G$ and this $q$.</p>""" + figure("a-hh-cond", r"""The experiment of this card, re-simulated (a new random 12 Hz stimulus added to $dV/dt$ at $I_b = 10$ µA/cm², spikes at the 40 mV upward crossing, iPRCs by Winfree's method at 23 currents from 7.5 to 13 µA/cm²). a: at $A = 2$ mV/ms one iPRC misses the trough; conditional iPRCs follow it. b: the operating point read off each interval tracks the true mean current on that interval (RMS difference 0.22 against a spread of 0.96 µA/cm²). c: one iPRC gives 5%, 9% and 18% error at $A$ = 0.4, 1 and 2; conditional iPRCs give 2% at all three (checks H1–H3).""") + r"""
<p>The textbook's notebook also has a version with the iPRCs “known”, using the true mean current on each interval; the version here uses only spike times and the neuron's precomputed iPRC family.</p>
"""
i = g2.index('<article class="card" id="card-L6-5">'); j = g2.index("</article>", i)
k = g2.rindex("</dl></div>", i, j)
words_add = "".join(f"<dt>{t}</dt><dd>{d}</dd>" for t, d in add65_words)
g2 = g2[:j] + M2.collect(add65) + g2[j:]
g2 = g2[:k] + M2.collect(words_add) + g2[k:]

# card L6.7: the Lebesgue amplitude sampler
add67_words = [("Lebesgue amplitude sampler (LAS)", "A level-crossing device: it reports the times at which the signal crosses any of a fixed set of levels."),
               ("Level crossing", "A time $t_k$ with $u(t_k) = q_l$ for one of the levels $q_1, \\dots, q_N$; the sample value is the level.")]
add67 = r"""<p><strong>Where irregular samples come from: the Lebesgue amplitude sampler</strong> (slide 42; book §6.7.1, Fig. 6.22; textbook notebook ch. 6 appendix; added December 2026). A level-crossing device fixes $N$ levels $q_1, \dots, q_N$ spanning the signal's range and reports each time $t_k$ at which $u$ crosses one of them. So $u(t_k) = q_l$ is known: an irregular amplitude sample, taken where the signal happens to be rather than where a clock says. The samples sit at the crossing times themselves, so the simplest decoder centres a sinc at each:</p>
""" + disp(r"u(t) = \sum_kc_k\,g(t - t_k),\qquad [G]_{jk} = g(t_j - t_k),\qquad [q]_j = u(t_j) = q_{l(j)},\qquad c = G^+q.") + r"""<p>The sufficient condition is the familiar one: every gap between crossings below $\pi/\Omega$. Crossings thin out at peaks and troughs, where the signal turns around between two levels, so the levels must be dense enough for the fastest turn-arounds. The textbook's notebook decodes with Theorem 9's form instead (crossing times as the partition, samples at their midpoints $s_k$); that uses values $u(s_k)$ that a level-crossing device does not report.</p>""" + figure("a-las", r"""The Lebesgue sampler on guide 2's 30 Hz stimulus. a: 15 levels between −0.4 and 0.4 and a sample at every crossing. b: recovery error against the number of levels, each point labelled with the largest gap between crossings ($\pi/\Omega$ = 16.7 ms). 15 levels: gaps below $\pi/\Omega$, error $2\times10^{-6}$ (check L1). 7 levels: largest gap 42 ms, error still $5\times10^{-6}$, because the gap condition is sufficient, not necessary. 4 levels: 5%; 3 levels: 100% (L2).""") + "\n"
i = g2.index('<article class="card" id="card-L6-7">'); j = g2.index("</article>", i)
k = g2.rindex("</dl></div>", i, j)
g2 = g2[:j] + M2.collect(add67) + g2[j:]
g2 = g2[:k] + M2.collect("".join(f"<dt>{t}</dt><dd>{d}</dd>" for t, d in add67_words)) + g2[k:]

# Pass 2
q68 = r"""<article class="q" data-q="q-L6-8"><header><span class="cid">L6.8</span><span class="chip PROVE">PROVE</span><label class="tick"><input type="checkbox" id="q-L6-8"> recalled cleanly</label></header><div class="prompt"><p><strong>(a)</strong> State and prove the compensation principle, and write the δ-free combinations of measurements for the IAF, LIF and ASDM.</p>
<p><strong>(b)</strong> Why does the δ-free decoder recover the ASDM's stimulus exactly but the IAF's only up to $(1+\varepsilon)u + \varepsilon b$? What fixes $\varepsilon$, and what breaks the method?</p>
</div><details><summary>Show answer</summary><p><strong>(a)</strong> Subtract consecutive t-transforms: $\int_{t_{l+1}}^{t_{l+2}}u - \int_{t_l}^{t_{l+1}}u = -b[\Delta_{l+1} - \Delta_l]$. IAF: $q_{k+1} - q_k = -b(\Delta_{k+1} - \Delta_k)$; LIF: $RCb[e^{-\Delta_{k+1}/RC} - e^{-\Delta_k/RC}]$; ASDM (sum): $q_{k+1} + q_k = (-1)^kb(\Delta_{k+1} - \Delta_k)$. Decode $c = (DG)^+(Dq)$.</p>
<p><strong>(b)</strong> Scaling the IAF's whole input, $b + u' = (1+\varepsilon)(b + u)$, with threshold $(1+\varepsilon)\kappa\delta$ gives the same spikes; the ASDM's input $u - z$ cannot be rescaled because $z = \pm b$ is fixed. One extra number fixes $\varepsilon$, e.g. the free-running interval $\kappa\delta/b$. A threshold that jitters from spike to spike does not cancel; $b$ must be known. Lemma 19's square $B$ reduces to the ordinary decoder.</p>
<p class="meta">Full version: Pass 1, card L6.8.</p></details></article>
"""
i = g2.index('data-q="q-L6-7"'); j = g2.index("</article>", i) + len("</article>\n")
g2 = g2[:j] + M2.collect(q68) + g2[j:]


def extend_q(page, qid, prompt, answer, M):
    i = page.index(f'data-q="{qid}"'); j = page.index("</article>", i)
    p = page.index('</div><details><summary>Show answer</summary>', i)
    page = page[:p] + M.collect(f"<p>{prompt}</p>\n") + page[p:]
    j = page.index("</article>", i)
    m = page.rindex('<p class="meta">Full version', i, j)
    return page[:m] + M.collect(f"<p>{answer}</p>\n") + page[m:]


g2 = extend_q(g2, "q-L6-5", r"<strong>(added)</strong> Why does one iPRC limit the decoder, and how do conditional iPRCs read the operating point from the spikes?",
              r"<strong>(added)</strong> The stimulus moves the operating point, so the period and the iPRC change from interval to interval. Read $\hat I_k = T^{-1}(t_{k+1} - t_k)$ from the period curve, take that cycle's iPRC, and use $\int\psi(s - t_k;\hat I_k)u = (\hat I_k - I_b)\int_0^{\Delta_k}\psi(\cdot;\hat I_k)$. In simulation: 18% → 2% at $A = 2$.", M2)
g2 = extend_q(g2, "q-L6-7", r"<strong>(added)</strong> How does a Lebesgue amplitude sampler produce irregular samples, how are they decoded, and when does it fail?",
              r"<strong>(added)</strong> Fixed levels $q_l$; a sample $u(t_k) = q_l$ at every crossing. Decode $u = \sum c_kg(\cdot - t_k)$, $[G]_{jk} = g(t_j - t_k)$, $c = G^+q$. Sufficient: gaps below $\pi/\Omega$; fails when levels are too sparse for the turn-arounds (3 levels: 100% error).", M2)

g2 = add_glossary(g2, [(M2.collect(t), M2.collect(d), w) for t, d, w in
                       [(t, d, "L6.8") for t, d in L68["words"]] + [(t, d, "L6.5") for t, d in add65_words] + [(t, d, "L6.7") for t, d in add67_words]], "")

verif2 = r"""<h2>Additions, December 2026</h2>
<p>Checks for card L6.8, the conditional-iPRC decoder in card L6.5 and the Lebesgue sampler in card L6.7. They reuse this guide's stimulus and encoders; the Hodgkin-Huxley model and its RK4 step are those of guide 5 (<code>g5_common.py</code>, shown in guide 5's Verification tab). 15 checks pass.</p>
""" + table(["Result", "Holds when", "With the condition", "Without it"], [
    ["δ-free ASDM decoder (L6.8)", "threshold constant", "error $2\\times10^{-7}$", "5% jitter: 23%"],
    ["δ-free IAF / LIF decoder (L6.8)", "one extra number fixes ε", "—", "returns $(1+\\varepsilon)u + \\varepsilon b$: ε = −0.21 (IAF), −1 (LIF)"],
    ["Ordinary decoder (L6.3)", "κδ known", "error $3\\times10^{-7}$", "10% wrong: 59%"],
    ["Conditional iPRCs (L6.5)", "iPRC family known", "2% at A = 0.4, 1, 2", "one iPRC: 5%, 9%, 18%"],
    ["Lebesgue sampler (L6.7)", "levels dense enough", "15 levels: $2\\times10^{-6}$", "3 levels: 100%"],
]) + f"<h2>Output (these cards)</h2><pre>{lines(['R', 'L', 'H'])}</pre><h2>Code: verify_additions.py</h2><pre>{html.escape(CODE)}</pre>"
i = g2.index('<section class="view" id="verification">'); j = g2.index("</section>", i)
g2 = g2[:j] + M2.collect(verif2) + g2[j:]
g2 = M2.render(g2)
assert "\x00" not in g2
open(os.path.join(SITE, "guide-2.html"), "w").write(g2)
print("guide-2.html", len(g2), "math", len(M2.items))

# =====================================================================================  GUIDE 1
M1 = Math()
g1 = base(1)
g1 = insert(g1, "Eight places where the slides are wrong or incomplete are listed below.</p>\n",
            "<p class=\"note\"><strong>Added December 2026</strong> from " + TEXTBOOK + ": card L4.6 now shows how the iPRC depends on the bias current, proves $dT/dI = -\\int\\psi$, and measures how the PIF's error grows with the input (checks N1–N3 at the end of the Verification tab).</p>\n".replace("$dT/dI = -\\int\\psi$", "dT/dI = −∫ψ"))
add46_words = [("iPRC family (manifold)", "The iPRC $\\psi(t, I)$ as a function of both the time since the spike and the bias current; book Figs 4.16–4.17 draw it as a surface."),
               ("Operating point", "The constant current, and so the limit cycle, about which the phase model is linearized.")]
add46 = r"""<p><strong>The iPRC depends on the bias current</strong> (added December 2026, from the textbook's chapter 4 notebook and its appendix; book Figs 4.14, 4.16, 4.17). $\psi(t, I)$ belongs to the limit cycle at one constant current $I$. Change $I$ and both the period and the curve change: the cycle shrinks and speeds up, and the neuron becomes less sensitive to a kick. A stimulus that moves the mean current therefore moves the neuron from one cycle to another, and a PIF built on one iPRC drifts out of date. That is a second reason, besides dropping $\tau$, why the PIF is only first-order accurate. The family also fixes how the period responds to the current:</p>
""" + disp(r"\frac{dT}{dI} = -\int_0^{T(I)}\psi(t, I)\,dt.") + deriv([
    ("Add a constant $\\varepsilon$ to the current for one whole cycle: by the iPRC, the next spike moves earlier by $\\varepsilon\\int_0^T\\psi(t, I)\\,dt$", "card L4.5 (iPRC: advance per unit input), first order"),
    ("That cycle is the cycle at current $I + \\varepsilon$, so $T(I + \\varepsilon) = T(I) - \\varepsilon\\int_0^T\\psi\\,dt + O(\\varepsilon^2)$", "definition of $T(I)$"),
    ("Divide by $\\varepsilon$ and let $\\varepsilon\\to0$", "calculus"),
]) + figure("a-iprc-family", r"""Hodgkin-Huxley (book constants, rest at 0 mV), iPRCs by Winfree's method (0.05 mV kicks). a: the iPRC at five bias currents. From $I$ = 7 to 70 µA/cm² the period falls from 16.3 to 7.6 ms and the peak sensitivity from 0.83 to 0.06 ms per mV (check N1). b: the period curve. At $I = 10$, $dT/dI = -0.485$ ms per µA/cm² against $-\int\psi\,dt = -0.468$ (N2, 3.5% apart). c: the PIF's spike-time error as a fraction of the shift it predicts, for a 12 Hz stimulus of amplitude $A$ at $I = 10$: 4% at $A = 0.25$, 17% at $A = 3$ (N3).""") + r"""
<p>Guide 2, card L6.5, uses this family to decode with a different iPRC on each interval, read off the spikes themselves.</p>
"""
i = g1.index('<article class="card" id="card-L4-6">'); j = g1.index("</article>", i)
k = g1.rindex("</dl></div>", i, j)
g1 = g1[:j] + M1.collect(add46) + g1[j:]
g1 = g1[:k] + M1.collect("".join(f"<dt>{t}</dt><dd>{d}</dd>" for t, d in add46_words)) + g1[k:]
g1 = extend_q(g1, "q-L4-6", r"<strong>(added)</strong> How does the iPRC depend on the bias current, and why is $dT/dI = -\int_0^T\psi(t, I)\,dt$?",
              r"<strong>(added)</strong> Each constant current has its own limit cycle, period and iPRC; higher current, shorter period, smaller iPRC. A constant extra current $\varepsilon$ for one cycle advances the spike by $\varepsilon\int\psi$, and that cycle is the one at $I + \varepsilon$, so $T(I+\varepsilon) = T(I) - \varepsilon\int\psi$. A stimulus that moves the mean current moves the neuron between cycles, which is why the PIF error grows with amplitude.", M1)
g1 = add_glossary(g1, [(M1.collect(t), M1.collect(d), "L4.6") for t, d in add46_words], "")
verif1 = r"""<h2>Additions, December 2026</h2>
<p>Checks for the material added to card L4.6. The Hodgkin-Huxley model and its RK4 step are those of guide 5 (<code>g5_common.py</code>); iPRCs by Winfree's method with all phases integrated together. 3 checks pass.</p>
""" + f"<h2>Output (card L4.6)</h2><pre>{lines(['N'])}</pre><h2>Code: verify_additions.py</h2><pre>{html.escape(CODE)}</pre>"
i = g1.index('<section class="view" id="verification">'); j = g1.index("</section>", i)
g1 = g1[:j] + M1.collect(verif1) + g1[j:]
g1 = M1.render(g1)
assert "\x00" not in g1
open(os.path.join(SITE, "guide-1.html"), "w").write(g1)
print("guide-1.html", len(g1), "math", len(M1.items))
