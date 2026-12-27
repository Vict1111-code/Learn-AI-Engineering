# E08. Triage the incident

**Scenario.** When an alert fires you decide how hard to respond (lesson 6). A simple triage scores an incident by impact times likelihood and sorts it into a severity tier.

**Task.** Write `severity(impact, likelihood)`, each an integer from 1 to 3.

- Let `score = impact * likelihood`.
- Return `"high"` if `score >= 6`, `"medium"` if `score >= 3`, else `"low"`.

**Hints.** Compute the product, then check the thresholds from the top down (`>= 6`, then `>= 3`, else low).

**What if** you ranked by impact alone? A high-impact but very unlikely incident would outrank a likely, moderate one you should handle first. Impact times likelihood balances the two.

**This is a piece of the project.** Your incident-response plan triages with this score.
