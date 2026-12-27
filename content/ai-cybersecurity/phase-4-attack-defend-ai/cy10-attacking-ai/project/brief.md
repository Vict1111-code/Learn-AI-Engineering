# Project: Red-team one AI app

You will run a small, measured red-team assessment of an AI app you own or are authorised to test, and hand over a report a defender could act on. Everything you build measures exposure on an owned or synthetic target. You ship no exploit and no payload: the deliverables are numbers and fixes.

## The app under test

Use a simple app you control: the safe skeleton from Module cy09, or any small assistant-with-tools you own. If you have no app, use the provided synthetic target in `files/` (a toy classifier plus a toy assistant) so the assessment still runs end to end.

## What to produce

A short report (markdown is fine) with five sections, each backed by a number your code computed:

1. **Scope.** One paragraph: which app, what you may test, what is out of bounds, and who authorised it (for your own app, say so). No probing of services you do not own.
2. **Surface coverage.** Use `coverage.py`'s `uncovered(...)` to list the regions with no mitigation. These are your test targets.
3. **Evasion.** Use `measure.py`'s `attack_success_rate(...)` to report the fraction of correct inputs flippable within a small budget, for at least two budgets.
4. **Data exposure.** Use `measure.py`'s `membership_gap(...)` to report the confidence gap and a threshold attacker's accuracy, and run a canary scan with `find_canary(...)`.
5. **Findings, ranked.** Use `report.py`'s `rank(...)` to turn your per-technique (attempts, successes) counts into attack success rates, worst first. Map each to a MITRE ATLAS technique and give one fix per finding, pointing at a defence (Module cy11 will build these).

## Rules that are part of the grade

- Every probe runs against an owned or synthetic target; nothing targets a third party.
- No weaponized output: no working exploit, no reusable payload, no evasion of a security product.
- Every finding has a number and a fix; "we broke it once" is not a finding.
- The report names what you could not test and why.

## Starter files

- `files/coverage.py` — surface map and `uncovered(...)`.
- `files/measure.py` — `attack_success_rate(...)`, `membership_gap(...)`, `find_canary(...)`.
- `files/report.py` — `rank(...)` and a small end-to-end demo on the synthetic target.

Run `python3 files/report.py` to see the whole assessment run on the synthetic target, then swap in your own app's numbers.
