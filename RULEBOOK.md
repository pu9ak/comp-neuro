# Study-guide rulebook (v2)

Purpose: turn a set of lecture slides into a two-pass study guide (Pass 1 read and understand, Pass 2 recall and prove) that has been checked by something other than the writer.

## Inputs

1. The slide deck (PDF) and the page range to cover.
2. The source the slides were made from (book chapter or paper).
3. Optional: homework, past exams, crib sheet.

## Steps, in order

1. **Read each slide as an image and as text.** Rasterize the pages; extract the text too. Where the two disagree, trust the image: text extraction drops symbols such as δ. Note any handwritten or typed notes the student left on the slides and answer each one on the relevant card.
2. **Find the source statement.** For every result on the slides, find the same result in the source and work from that wording. If you cannot find it, write "source not found".
3. **List what is assumed but not stated**: prerequisites, notation, sign conventions, conditions.
4. **Group the slides into concept cards.** One card = one result a student could be asked to state or prove in an exam. Intermediate formulas belong inside that card's derivation, not on cards of their own. Expect roughly one card per 4 to 8 slides. Classify every item on the slides with exactly one tag:
   - DEFINITION: names a quantity or a model.
   - ASSUMPTION: something taken as true without argument.
   - PROVE: a claim that follows from the definitions and assumptions by a derivation the student can reproduce.
   - KNOW: a claim to state and use, whose proof is outside the slides.
   - EMPIRICAL: a number or formula obtained by fitting data.
5. **Write Pass 2 before Pass 1.** For each PROVE card write two blank-page prompts: (a) state and prove; (b) what breaks if a named assumption is dropped. For each other card write one prompt. Put all prompts in their own Pass 2 section, separate from the Pass 1 cards, with a short answer hidden under each prompt (a collapsed block). The answer is a skeleton of the proof, not the full derivation.
6. **Write Pass 1** with the fixed template below.
7. **Verify** every PROVE card (see Verification).
8. **Report discrepancies**: every slide step you could not reproduce, or that disagrees with the source.
9. **Map** each Pass 2 prompt to a homework or exam question. If none were provided, map to the learning objectives and the questions printed on the slides, and say that no homework or exam was available.
10. **End with** what you could not verify and the one derivation to take to office hours. Choose the claim the slides assert without proof, or the one you could only test numerically. Do not choose something you fully verified.

## Fixed template for a Pass 1 card

- Title, tag, slide pages, source section.
- **Question it answers** (one sentence).
- **Idea in plain words** (2 to 4 sentences, no formulas; use signals, systems or linear algebra intuition).
- **Needs first** (prerequisites and unstated assumptions for this card).
- **Formal statement**, with its conditions.
- **Derivation** (PROVE cards only) as a numbered table: step, equation, justification. Every step carries one justification label: definition, assumption, algebra, calculus, a named law or theorem, or "card X" when it reuses an earlier card. No skipped steps. Mark any step the slide leaves out.
- **Check**: one unit check or one limiting case.
- **If an assumption is dropped**: what fails.

## Verification

- Re-derive each equation without looking at the slide's algebra.
- Check the algebra in SymPy.
- A result is quantitative if it predicts a number you can measure in a simulation: a spike time, a period, a voltage, a current. For each one, simulate the underlying model directly (integrate its differential equation; do not evaluate the formula being tested) twice: once with every stated condition satisfied (the result must hold), once with one named condition violated (the result must fail). Also test the slide's stated condition at its edge; if the result fails while the stated condition holds, that is a discrepancy.
- State the parameters, the step size and the tolerance. Use the slides' own parameter values when they give any.
- Print PASS or FAIL for each check and include the code and output.

## Pass/fail checklist

1. Every slide in the range belongs to a card or is listed as skipped with a reason.
2. Every item has exactly one tag.
3. Every PROVE card has a derivation table and each step has a justification label.
4. Every PROVE card has one check and one dropped-assumption line.
5. Every PROVE card has two Pass 2 prompts; every other card has one.
6. Every Pass 2 prompt can be answered from Pass 1 alone.
7. Every PROVE card has at least one SymPy check, and one simulation if it is quantitative.
8. Code and output are included.
9. Discrepancies are listed with slide page numbers.
10. The guide ends with what was not verified and one office-hours derivation.

## Output

Markdown with LaTeX between dollar signs, in this order: how to use; unstated assumptions; classification table; Pass 1 cards; Pass 2 prompts; verification (summary table, output, code); discrepancies; coverage map; not verified; office hours.

## What changed from v1 to v2

v1 was given, with nine held-out slides (Lecture 4, slides 28 to 36) and the matching book pages, to a smaller model (Claude Haiku) that had seen nothing else. Its guide passed checklist items 1 to 5 and 7 to 10: it produced labelled derivation tables, ran 22 checks, and found on its own the same flaw in the slides' PRC condition that this guide reports. It also listed 15 places where it had to guess. The rules were revised where its output or its guesses showed a gap:

| Gap seen in the test | Rule changed |
|---|---|
| 10 cards for 9 slides: every intermediate formula became a card | Step 4 now defines a card as one examinable result and gives an expected density |
| Pass 2 prompts were placed under each Pass 1 card, so the answers were on the reading page | Step 5 now requires a separate Pass 2 section with collapsed answers |
| Office-hours item was a result it had already fully verified | Step 10 now says to pick an asserted or only-numerically-tested claim |
| No label for a step that reuses an earlier card | Template adds the label "card X" |
| Derivation tables forced onto DEFINITION and KNOW cards | Template restricts the table to PROVE cards |
| "Quantitative" and "violated" undefined; parameters and tolerances chosen ad hoc | Verification now defines both and requires stated parameters, step size and tolerance |
| It simulated by forward Euler with its own parameters | Verification now says to use the slides' parameters when given |
| Text extraction dropped δ; it recovered by reading the images | Step 1 now says the image wins |
| Homework mapping silently skipped | Step 9 now gives the fallback |

Not re-tested: v2 itself has not been run on a second held-out set.
