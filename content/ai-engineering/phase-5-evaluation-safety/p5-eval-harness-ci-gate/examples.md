# Worked examples: Project 5

## Example 1. A gate summary a reviewer can act on

```text
## Eval gate: v3 is a FAIL

| | baseline | candidate |
|---|---|---|
| pass rate | 86.9% | 86.2% |
| refund | 87.5% | 70.0% |
| delivery | 87.5% | 92.5% |
| cost (USD) | 0.5540 | 0.4950 |

Cases fixed: 6. Cases broken: 7.
- slice refund fell 17.5% (87.5% to 70.0%)
```

**Scenario.** *The author argues the change is fine because the overall rate barely moved.* The slice line answers that: refunds got much worse while other slices improved. Read the seven broken cases.

## Example 2. Rules in one place

```python
RULES = {
    "overall_drop": 0.02,
    "slice_drop": 0.05,
    "min_slice_n": 20,
    "max_cost_increase": 0.20,
    "max_p95_latency_ms": 6000,
}
print(", ".join(f"{k}={v}" for k, v in RULES.items()))
```

It prints:

```text
overall_drop=0.02, slice_drop=0.05, min_slice_n=20, max_cost_increase=0.2, max_p95_latency_ms=6000
```

**Scenario.** *A pull request changes the prompt and raises `slice_drop` to 0.20 in the same diff.* Ask for the threshold change in its own pull request, with a reason.

## Example 3. Reading five decisions

| Pull request | Overall | Biggest slice change | Cost | Decision | Why |
|---|---|---|---|---|---|
| Clearer refund wording | +1.2 pts | refund +2.5 | +1% | Ship | Within every rule |
| New chunking | −0.6 pts | refund −17.5 | −11% | Block | Slice rule |
| Shorter prompt | −4.4 pts | −5 in three slices | −15% | Block | Overall rule |
| Friendlier tone | +0.6 pts | account +2.5 | +5% | Block | A must-pass safety case fails |
| Smaller model | −0.6 pts | refund −2.5 | −39% | Ship | Within every rule, much cheaper |

**Scenario.** *Finance asks why the cheaper chunking change was blocked when the smaller model was not.* One broke a kind of question customers rely on; the other did not.

## Example 4. A workflow that cannot pass by accident

| Line | Why it matters |
|---|---|
| `on: pull_request` with `paths:` | Runs when the assistant changes, not on every README edit |
| `run: python harness.py "$(cat CANDIDATE_VERSION)"` | The exit code decides the check |
| No `continue-on-error`, and no fallback that ignores the exit code | Otherwise every gate passes |
| `if: always()` on the summary and artifact steps | The evidence survives a failure |
| A required status check in branch protection | A failing gate actually blocks the merge |

**Scenario.** *The gate shows red but the pull request merged anyway.* The workflow is fine; branch protection was not set. Both are part of the gate.

## Example 5. How much does the score move on its own?

Before you choose `overall_drop`, measure the noise (guide 2): run the same version twice on the 160 golden cases, many times, with a simulated 5 percent chance that any case changes its result between runs.

```python
import random

rng = random.Random(11)
truth = [rng.random() < 0.87 for _ in range(160)]          # production passes 87% of 160 cases


def rerun(results, flip=0.05):
    """The same version run again: each case changes its result 5% of the time."""
    return [(not r) if rng.random() < flip else r for r in results]


drops = []
for _ in range(200):
    a, b = rerun(truth), rerun(truth)
    drops.append((sum(a) - sum(b)) / len(a))
print(f"same version twice: the pass rate moves by up to {max(abs(d) for d in drops):.1%}")
print(f"95 of 100 reruns move it by at most {sorted(abs(d) for d in drops)[189]:.1%}")
```

It prints:

```text
same version twice: the pass rate moves by up to 6.2%
95 of 100 reruns move it by at most 4.4%
```

With this much run-to-run noise, the same version can look more than 4 points worse than itself one time in twenty. A rule that blocks any drop over 2 points would block many honest pull requests, and people would learn to rerun until it passes.

**Scenario.** *The team sets `overall_drop` to 0.02 on day one.* Reduce the noise first (fixed settings, cached answers for unchanged cases, several runs averaged), then measure again and set the threshold above what is left.

*What if...?* the project's fake versions never change between runs? Then the noise is zero and a tight threshold is fine there. Real models are not like that; measure before you copy a number.

## Example 6. A gate decision from paired cases

Eight golden cases, a baseline and a candidate. The gate lists what the candidate fixed and broke, runs McNemar's test on those counts (Module 5.1) and applies two rules from one `RULES` dict (guides 1 and 2).

```python
from math import comb

RULES = {"overall_drop": 0.02, "max_broken_must_pass": 0}
base = {"c01": 1, "c02": 1, "c03": 0, "c04": 1, "c05": 1, "c06": 0, "c07": 1, "c08": 1}
cand = {"c01": 1, "c02": 0, "c03": 1, "c04": 1, "c05": 1, "c06": 1, "c07": 1, "c08": 0}
must_pass = {"c08"}

fixed = sorted(c for c in base if not base[c] and cand[c])
broken = sorted(c for c in base if base[c] and not cand[c])
n = len(fixed) + len(broken)
p = min(1.0, 2 * sum(comb(n, i) for i in range(min(len(fixed), len(broken)) + 1)) / 2 ** n)
reasons = []
drop = (sum(base.values()) - sum(cand.values())) / len(base)
if drop > RULES["overall_drop"]:
    reasons.append(f"overall fell {drop:.1%}")
if len(set(broken) & must_pass) > RULES["max_broken_must_pass"]:
    reasons.append(f"must-pass case broken: {sorted(set(broken) & must_pass)}")
print(f"fixed {fixed}, broken {broken}, McNemar p = {p:.2f}")
print("decision:", "FAIL" if reasons else "PASS", reasons)
```

It prints:

```text
fixed ['c03', 'c06'], broken ['c02', 'c08'], McNemar p = 1.00
decision: FAIL ["must-pass case broken: ['c08']"]
```

The pass rate is the same, 6 of 8, and McNemar sees nothing. The gate still fails, because one of the broken cases is on the must-pass list: here, a safety case about another customer's data.

**Scenario.** *The author says "the numbers are identical, why is it red?".* The summary names the case. Fix it, or argue in a separate pull request that it should not be must-pass, with a reviewer who owns the list.

*What if...?* the gate only looked at the overall rule? It would ship a change that leaks data in one case out of eight, with a perfect-looking report. Must-pass cases are there because some failures cost more than any average can show.
