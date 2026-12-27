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
