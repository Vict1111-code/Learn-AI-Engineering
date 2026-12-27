---
id: g04
title: Writing the report
minutes: 55
---

## Concept

The report is the deliverable, and most of its readers are not security specialists. A good assessment report has two layers: an **executive summary** a manager can act on in two minutes, and a **findings section** an engineer can fix from. Both rest on the numbers you measured, and neither contains a recipe. This guide is how to turn the before/after table from guide 3 into that document, the portfolio piece the whole course was building toward.

## Deep dive

The report has a fixed shape, borrowed from the OWASP Web Security Testing Guide and adapted for an AI app.

- **Executive summary.** Three or four sentences: what was assessed, the overall posture, the worst one or two findings by risk, and whether they were closed. A non-specialist reads only this, so it carries the headline, not the method. "The assistant was assessed against the cy10 attack classes; indirect injection was the main risk and is now contained to a few percent behind a human gate; one residual item remains for monitoring."
- **Scope and method.** One paragraph each: what was in and out of bounds and who authorised it (guide 1), and how each class was measured (guide 2). This is what makes the findings checkable.
- **Findings, ranked.** One entry per finding, worst-first: the technique, the before and after rate, the MITRE ATLAS id, the control applied, and the residual risk. Each is a few plain sentences, no payload and no step-by-step attack. Rank by risk (rate times impact), so the reader fixes the worst first.
- **Residual risk and operations.** What remains after the controls, and how it is covered: the human gate, the monitoring thresholds, the rollback plan (cy11, guide 6). This is the honest close: not "secure", but "here is what is left and how we watch it".
- **Appendix.** The scope document, the raw rates, and the ATLAS mapping, for a reader who wants to check your work.

Two rules govern the writing. **No recipes:** state what is wrong, how serious, and how to fix it, never a working exploit; a reader who wanted to attack should learn nothing usable. And **write for the reader named in the scope:** plain language in the summary, precise detail in the findings, and never jargon where a plain word does. A report that a manager cannot act on and an engineer cannot fix from has failed, however good the testing behind it.

## Real-life scenario

A developer turns their before/after table into a two-page report: an executive summary that says the assistant is now in good shape with one monitored residual, a findings section an engineer could fix from, and an appendix with the scope and raw numbers. They bring it to an interview as evidence they can assess and harden an AI system, not just talk about it. The reader does not need to run anything to trust it, because every claim has a number and an ATLAS id behind it.

*What if the report had led with the method instead of the summary?* A busy reader would stop before the headline. The summary first is what makes it act-on-able.

*What if a finding included the working payload?* The report would itself be a weapon, and it would fail the no-recipes rule. The fix and the number, never the exploit.

## Common mistakes

- No executive summary, so a non-specialist cannot act on it.
- A finding with no before/after number or no ATLAS id.
- Ranking by how interesting a finding is, not by risk.
- Including a working exploit or step-by-step attack.
- Claiming "secure" instead of stating the residual and how it is watched.

## Check yourself

1. What are the two layers of the report, and who reads each?
2. What goes in a single finding entry?
3. How do you rank the findings, and why?
4. What does the residual-risk section honestly say instead of "secure"?
5. What are the two rules that govern the writing?

## Sources

Composed from the OWASP Web Security Testing Guide (reporting), the NIST AI Risk Management Framework, MITRE ATLAS, and the reporting discipline of Module cy13.
