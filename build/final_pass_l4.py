"""Add the 'Final pass · Lecture 4' tab to guide-1.html: the core concepts of Lecture 4 retold as one
storyline with short derivations, every card marked to revise by default.

Re-runnable: removes any earlier copy of the tab, its nav link, its CSS and its pointer, then inserts
fresh ones. Run revise_marks.py afterwards (it gives the cards their Revise buttons):

    cd build && NODE_PATH=/path/to/node_modules python3 final_pass_l4.py && python3 revise_marks.py
"""
import os, re
from htmltools import Math, table, disp

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PAGE = os.path.join(ROOT, "guide-1.html")
VIEW = "final-l4"

CSS = """<style id="final-css">
.chip.REVISE{color:var(--hl-ink,#8a5a00);background:var(--hl-bg,#fff3c4)}
.final-pointer{border-left:4px solid var(--hl-line,#d9a21b);padding:.4rem .8rem;margin:0 0 1rem}
</style>
"""


def card(n, title, meta, body):
    return (f'<article class="card" id="card-F4-{n}" data-revise-default="1"><header><span class="cid">F4.{n}</span>'
            f'<h3>{title}</h3><span class="chip REVISE">REVISE</span><p class="meta">{meta}</p></header>\n{body}</article>\n')


def p(label, text):
    return f"<p><strong>{label}</strong> {text}</p>\n" if label else f"<p>{text}</p>\n"


def recall(text):
    return f'<p><strong>Recall check.</strong> Close the card and {text}</p>\n'


INTRO = (
    '<div class="orient">\n<h2>What this tab is</h2>\n'
    + p("", "A second, shorter telling of Lecture 4, written after Pass 1 proved heavy going. It follows one storyline "
            "and replaces the long derivation tables of cards L4.2 to L4.6 with short arguments that give the same results. "
            "Every card here starts marked to revise. Read a card, close it, do its recall check, and unmark it once it comes back cleanly.")
    + p("The one idea.", "Lecture 3 showed that multiplicative input only changes how fast the neuron moves round its loop, so the "
            "neuron is an ideal integrate-and-fire (IAF) circuit. Lecture 4 deals with additive input, a current added to "
            "$\\dot V$, and turns it back into Lecture 3. Track phase (time along the loop) instead of voltage. Under input, "
            "phase advances at the rate")
    + disp(r"\frac{d(\text{phase})}{dt} = 1 + \psi(\text{phase})\,\frac{u(t)}{C},")
    + p("", "where $\\psi$ is the neuron's sensitivity at that point of the cycle. A clock with a variable speed is "
            "Lecture 3's IAF again. Every card is either computing $\\psi$ for the LIF or justifying this equation.")
    + p("L4.1 (ASDM) is a side branch.", "It is Lecture 3 plus a sign flip after each spike: the integrator ramps up to "
            "$+\\delta$, then down to $-\\delta$. Learn $\\int_{t_k}^{t_{k+1}} u\\,ds = (-1)^k[2\\delta - b(t_{k+1}-t_k)]$ and move on; "
            "nothing later depends on it.")
    + p("What to skip on a first read of Pass 1.", "Read the idea, the formal statement and the shortcuts here. The checks, "
            "simulation numbers, slide-error notes and “if an assumption is dropped” paragraphs are second-pass material. "
            "The exception is the condition $V_o(\\theta)+v<\\delta$ in F4.2, a likely exam trap.")
    + "</div>\n"
)

F1 = card(1, "The LIF orbit is an RC step response", "Final pass · shortcut for card L4.2",
    p("Question it answers.", "Where does $V_o(t) = Rb\\,(1-e^{-t/RC})$ come from, and why does it give the period?")
    + p("Kirchhoff.", "The constant current $b$ splits between the capacitor and the resistor:")
    + disp(r"b = C\frac{dV}{dt} + \frac{V}{R}, \qquad V(0) = 0 \;\text{(just reset).}")
    + p("Where it ends up.", "Set $\\dot V = 0$: all the current goes through the resistor, so $V_\\infty = Rb$.")
    + p("How it gets there.", "Measure the gap to that endpoint, $W = V - Rb$:")
    + disp(r"\frac{dW}{dt} = -\frac{W}{RC}, \quad W(0) = -Rb \;\;\Rightarrow\;\; W(t) = -Rb\,e^{-t/RC} \;\;\Rightarrow\;\; V_o(t) = Rb\left(1-e^{-t/RC}\right).")
    + p("", "The gap shrinks exponentially with time constant $RC$, as in every first-order linear system.")
    + p("Period.", "Set $V_o(T) = \\delta$:")
    + disp(r"T = RC\ln\frac{Rb}{Rb-\delta}, \qquad \text{needs } Rb > \delta.")
    + p("", "If the endpoint $Rb$ is below threshold the neuron never fires. The t-transform is the same statement with $u$ "
            "included: the filtered input reaches $\\delta$ at $t_{k+1}$.")
    + recall("derive $V_o(t)$ and $T$ from Kirchhoff's law in under two minutes."))

F2 = card(2, "The PRC in two lines", "Final pass · shortcut for card L4.3",
    p("Question it answers.", "How far does a kick of size $v$ at phase $\\theta$ move the next spike?")
    + p("Key fact.", "The LIF state is a single number. A kick that raises $V$ by $v$ lands the neuron on a voltage the "
            "orbit would have reached later anyway, and from there it follows the same curve. So the spike advance $P$ solves")
    + disp(r"V_o(\theta + P) = V_o(\theta) + v.")
    + p("Plug in $V_o$.", "")
    + disp(r"Rb\,e^{-\theta/RC}\left(1 - e^{-P/RC}\right) = v \;\;\Rightarrow\;\; P = \mathrm{PRC}(\theta,b,v) = RC\ln\frac{Rb}{Rb - v\,e^{\theta/RC}}.")
    + p("Why late kicks matter more.", "$e^{\\theta/RC}$ grows with $\\theta$: an early kick has longer to leak away before the threshold.")
    + p("The trap.", "The argument assumes the kick does not fire the neuron by itself:")
    + disp(r"V_o(\theta) + v < \delta.")
    + p("", "The slides' condition $v < Rb-\\delta$ only keeps the logarithm defined. Near the end of the cycle the true bound "
            "shrinks to zero (Pass 1 card L4.3: at $\\theta=70$ ms, $v=0.5$ the neuron fires at once).")
    + recall("write the defining equation $V_o(\\theta+P) = V_o(\\theta)+v$ and solve it for $P$."))

F3 = card(3, "The iPRC is 1/speed, and Malkin's normalization", "Final pass · shortcut for card L4.5",
    p("Question it answers.", "What is the sensitivity $\\psi$, and why does $\\psi\\cdot f = 1$?")
    + p("Sensitivity = 1 / speed.", "For a small kick, the time you jump ahead is the voltage step divided by how fast the orbit "
            "is moving at that moment:")
    + disp(r"\psi(\theta) = \frac{1}{\dot V_o(\theta)} = \frac{1}{(b/C)\,e^{-\theta/RC}} = \frac{C}{b}\,e^{\theta/RC}.")
    + p("", "This matches the series expansion of the PRC (its first-order coefficient in $v$). Near threshold the orbit is slow, "
            "so one volt is worth many milliseconds.")
    + p("Normalization as linear algebra.", "Treat $\\psi$ as a linear map from “how far the state moved” to “how much time "
            "it gained”: a kick $\\Delta x$ moves the spike by $\\psi\\,\\Delta x$. Letting the neuron run along its own orbit "
            "for a time $dt$ moves the state by its velocity times $dt$, which is $f\\,dt$, and that is exactly $dt$ of phase:")
    + disp(r"\psi\cdot(f\,dt) = dt \;\;\Rightarrow\;\; \psi\cdot f = 1.")
    + p("1-D check (LIF).", "$f(V) = (Rb-V)/RC$, which on the orbit equals $\\frac{b}{C}e^{-\\theta/RC}$. Inverting gives "
            "$\\psi = \\frac{C}{b}e^{\\theta/RC}$, the same as above.")
    + p("4-D (Hodgkin-Huxley).", "$\\psi$ is a row vector and $\\psi\\cdot f = 1$ is one equation. It fixes only the component "
            "along the orbit's direction. The sensitivity to off-orbit directions, such as a kick to $V$ alone, comes from "
            "Malkin's adjoint equation $\\dot\\psi = -A^T\\psi$; the normalization just sets the scale, like an initial condition.")
    + recall("explain in one sentence why $\\psi\\cdot f = 1$, and get the LIF's $\\psi$ from it."))

F4 = card(4, "A continuous input is a stream of tiny kicks", "Final pass · shortcut for cards L4.4 and L4.5",
    p("Question it answers.", "Where does $\\frac{d\\tau}{dt} = \\psi(t+\\tau)\\,u(t+t_k)/C$ come from?")
    + p("Argument.", "In a time $dt$ the input adds $u\\,dt/C$ volts. That little kick advances the spike by "
            "$\\psi(\\text{current phase})\\cdot u\\,dt/C$. The current phase is clock time plus the shift accumulated so far, $t+\\tau$:")
    + disp(r"\frac{d\tau}{dt} = \psi(t+\tau)\,\frac{u(t+t_k)}{C}, \qquad \tau(0)=0.")
    + p("", "The closed form of card L4.4, $\\tau = RC\\ln\\frac{RCb}{RCb-U(t)}$, is the exact solution of this equation for the "
            "LIF: a consequence, not a second thing to memorize.")
    + p("Why $t_k$ appears in $u$: two clocks.", "$t$, $\\tau$ and $\\psi$ use local time, the time since the last spike, which "
            "resets to 0 at each spike, because phase is measured from the spike. $u$ is given in absolute (lab) time; the stimulus "
            "does not know when the neuron fired. Local time $t$ is absolute time $t_k+t$, so the input now is $u(t_k+t)$. "
            "Card L4.6's Hodgkin-Huxley formulas integrate over absolute time $s$ and write $\\psi(s-t_k)$ instead: the same "
            "conversion the other way round.")
    + recall("derive the $d\\tau/dt$ equation from the tiny-kicks picture, and say which clock each symbol uses."))

F5 = card(5, "The PIF: exact for the LIF, first-order for Hodgkin-Huxley", "Final pass · shortcut for card L4.6",
    p("Question it answers.", "What circuit replaces a neuron with additive input, and how good is it?")
    + p("The payoff.", "A spike happens when the phase reaches the natural period:")
    + disp(r"\int_{t_k}^{t_{k+1}} \left[1 + \psi(s - t_k)\,u(s)\right] ds = \delta_{k+1} - \delta_k.")
    + p("", "Project (multiply by $\\psi$), integrate, fire. It is the Lecture 3 IAF with one extra multiplier in front.")
    + p("Yes, the PIF approximates Hodgkin-Huxley.", "Lecture 4's goal is to replace HH with additive input by a PIF, as "
            "Lecture 3 replaced HH with multiplicative input by an IAF; here the replacement is only approximate. The HH state "
            "$x\\in\\mathbb{R}^4$ circulates on a loop. Give every state near the loop a phase $\\phi(x)$, the point on the loop it "
            "is in step with. A small kick changes the phase by a first-order Taylor step:")
    + disp(r"\phi(x+\Delta x) \approx \phi(x) + \nabla\phi\cdot\Delta x, \qquad \psi = \nabla\phi \text{ on the loop.}")
    + p("", "The input enters only the voltage equation, $\\Delta x = [u\\,dt,0,0,0]^T$, so only the $V$-component of $\\psi$ "
            "matters: that is the scalar $\\psi$ in the PIF.")
    + p("What is thrown away.", "(1) The state is no longer on the loop: tiny kicks add up and push it off, and off the loop the "
            "true sensitivity differs from $\\psi$, which is only defined on the loop. No phase model can produce a skipped "
            "spike. (2) Higher-order Taylor terms, of order $u^2$. (3) In the reduced PIF, the $\\tau$ inside $\\psi$ as well. "
            "The LIF escapes (1) and (2): its state is one number, so it is always on its loop, and with a continuous input each "
            "kick is infinitesimal. In Pass 1's table the reduced PIF's error grows from 7% to 64% of the shift as the amplitude rises.")
    + p("Same logic gives $dT/dI$.", "Raise the current by $\\varepsilon$ for a whole cycle. Every instant contributes "
            "$\\varepsilon\\psi\\,dt$ of advance, so")
    + disp(r"\frac{dT}{dI} = -\int_0^{T} \psi\,dt.")
    + recall("write the PIF t-transform, and list the three things the HH approximation throws away."))

F6 = card(6, "Three equivalences: IAF, LIF and PIF", "Final pass · ties together cards L3.5, L4.2 and L4.6",
    p("Question it answers.", "Which circuit is equivalent to which, and how can a leaky neuron equal a leak-free one?")
    + p("The map.", "")
    + table(["Lecture", "Neuron", "Equivalent circuit", "Exact?"], [
        ("3", "HH, multiplicative input", "ideal IAF (no leak)", "exact"),
        ("4", "LIF", "PIF, leak moved into $\\psi$", "exact (with $\\tau$ inside $\\psi$)"),
        ("4", "HH, additive input", "PIF", "first order in $u$"),
    ])
    + p("Lecture 3 is the ideal IAF, not the LIF.", "Card L3.5's t-transform has no exponential weighting, "
            "$\\int_{t_k}^{t_{k+1}} u\\,ds = \\delta_{k+1}-\\delta_k - b(t_{k+1}-t_k)$: phase just adds up the input. The LIF is the "
            "$R<\\infty$ version; $R\\to\\infty$ turns it back into the ideal IAF.")
    + p("Side by side.", "")
    + table(["", "LIF", "PIF"], [
        ("Tracks", "voltage $V$ (volts)", "phase shift $\\tau$ (seconds)"),
        ("Integrator", "leaky (RC)", "ideal, no leak"),
        ("Input weighted", "by age: $e^{-(t_{k+1}-s)/RC}$", "by phase: $\\psi = \\frac{C}{b}e^{\\theta/RC}$"),
        ("Fires when", "$V$ reaches $\\delta$", "clock time + $\\tau$ reaches $T$"),
    ])
    + p("Why the two weightings are the same.", "With $s$ the time since the last spike and $\\Delta = t_{k+1}-t_k$, input arriving "
            "at $s$ survives to the spike with weight")
    + disp(r"e^{-(\Delta-s)/RC} = \underbrace{e^{-\Delta/RC}}_{\text{same for every } s}\cdot\, e^{s/RC}.")
    + p("", "The only part that depends on when the input arrived is $e^{s/RC}$, the shape of $\\psi$. LIF view: early input "
            "mattered, but it has decayed. PIF view: early input never decays, but it was worth little when it arrived, because "
            "the neuron was insensitive then.")
    + p("The two t-transforms.", "")
    + disp(r"\text{LIF:}\quad \int_0^{\Delta} u(s+t_k)\,e^{-(\Delta-s)/RC}\,ds = C\delta - CRb\left[1-e^{-\Delta/RC}\right]")
    + disp(r"\text{PIF:}\quad \int_0^{\Delta} \psi\big(s+\tau(s)\big)\,\frac{u(s+t_k)}{C}\,ds = T - \Delta")
    + p("", "The PIF reads: the total phase gained from the input equals the time by which the spike came early.")
    + p("Caveat.", "The equivalence is exact only with $\\tau$ inside $\\psi$, i.e. $\\psi(s+\\tau)$: the weight is read at the "
            "neuron's actual phase, not the clock time. Drop it (the reduced PIF) and even the LIF is matched only approximately.")
    + recall("fill in the three-row map and explain in two sentences why a leak-free PIF can reproduce the LIF exactly."))

POINTER = ('<p class="final-pointer" id="final-l4-pointer"><strong>Heavy going?</strong> The '
           '<a href="#final-l4">Final pass · Lecture 4</a> tab tells this lecture as one storyline with short derivations.</p>\n')


def main():
    s = open(PAGE, encoding="utf-8").read()
    # remove earlier copies
    s = re.sub(rf'<section class="view" id="{VIEW}">.*?</section>\n?', "", s, flags=re.S)
    s = re.sub(rf'<a href="#{VIEW}" data-view="{VIEW}">.*?</a>', "", s)
    s = re.sub(r'<style id="final-css">.*?</style>\n?', "", s, flags=re.S)
    s = re.sub(r'<p class="final-pointer" id="final-l4-pointer">.*?</p>\n?', "", s, flags=re.S)

    m = Math()
    body = m.collect(f'<section class="view" id="{VIEW}"><h1>Final pass · Lecture 4</h1>\n'
                     + INTRO + F1 + F2 + F3 + F4 + F5 + F6 + "</section>\n")
    section = m.render(body)

    # nav link after Pass 2
    a = '<a href="#pass2" data-view="pass2">Pass 2 · Recall + prove</a>'
    assert s.count(a) == 1
    s = s.replace(a, a + f'<a href="#{VIEW}" data-view="{VIEW}">Final pass · Lecture 4</a>')
    # section after the Pass 2 section (before Verification)
    v = '<section class="view" id="verification">'
    assert s.count(v) == 1
    s = s.replace(v, section + v)
    # router accepts the new view
    if f"|{VIEW}|" not in s:
        old = "pass1-l[2345]|pass2|"
        assert s.count(old) == 1
        s = s.replace(old, f"pass1-l[2345]|pass2|{VIEW}|")
    # css and pointer from the Pass 1 tab
    s = s.replace("</head>", CSS + "</head>", 1)
    h = '<section class="view" id="pass1-l4"><h1>Pass 1 · Lecture 4</h1>\n'
    assert s.count(h) == 1
    s = s.replace(h, h + POINTER)
    open(PAGE, "w", encoding="utf-8").write(s)
    print("final pass tab written:", PAGE)


if __name__ == "__main__":
    main()
