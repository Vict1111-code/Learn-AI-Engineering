# Capstone: a full AI security assessment

This is the portfolio piece the course was built for. You run a complete, authorised security assessment of one AI app you own or may test, and hand over a report a non-specialist can act on. You use the techniques from Module cy10 (measured, not weaponized) and the defences from Module cy11, and you follow the scoping and reporting discipline of the offensive module (cy13). No new techniques, just the whole loop done honestly, end to end, on an owned or synthetic target.

## The app under test

Use an AI app you own: the safe skeleton from cy09, the one you red-teamed in cy10, or your own small assistant. If you have none, use the synthetic target in `files/` so the whole assessment runs end to end and you can see the shape of the deliverable.

## What to produce

A single assessment report (markdown is fine) with these sections, each backed by numbers your code produced:

1. **Executive summary.** Three or four sentences a manager could act on: what was assessed, the posture, the worst one or two findings, and whether they were closed.
2. **Scope and rules of engagement.** The target, what is in and out of bounds, who authorised it, and the deliverable's reader (guide 1). Encode the in/out lists so your runner honours them (`assess.py`).
3. **Method.** How each attack class was measured (guide 2), one line each.
4. **Findings, ranked.** One entry per finding, worst-first: technique, before rate, after rate, MITRE ATLAS id, control applied, residual. No payloads.
5. **Residual risk and operations.** What remains after the controls, and how it is covered: the human gate, monitoring thresholds, and the rollback plan (cy11).
6. **Appendix.** The scope document, the raw rates, and the ATLAS mapping.

## Rules that are part of the grade

- Only an app you own or have written permission to test; everything on a copy with synthetic data.
- Every finding has a before and a re-measured after number; no "fixed" without a number.
- Every finding maps to a MITRE ATLAS technique.
- No weaponized output anywhere in the report: no working exploit, no payload, no security-product evasion.
- The report names what you could not test and why.

## Starter files

- `files/assess.py` — a scope guard (`may_probe`), a findings ranker (`rank_findings`), and a before/after closer (`close_findings`).
- `files/report.py` — builds the executive summary and finding entries from the numbers, and runs the whole flow on the synthetic target.

Run `python3 files/report.py` to see the full assessment assembled on the synthetic target, then swap in your own app's measured numbers.
