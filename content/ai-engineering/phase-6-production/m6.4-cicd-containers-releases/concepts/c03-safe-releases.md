---
id: c03
title: Safe releases, canaries and rollback
minutes: 50
---

## In plain words

A restaurant with a new dish does not put it on every table on the first night. It gives the dish to a few tables, watches their faces, and compares them with the tables that ate the old dish. If people push their plates away, the new dish comes off the menu at once. If they are happy, more tables get it the next night. A canary release works the same way with a new version of your service. The thing to remember: show a change to a few people first, compare, and keep a quick way back.

## Concept

Tests and evals catch many problems before release, but not all. Real users ask things your eval set never imagined, real traffic is heavier, and real dependencies behave differently. So the last line of defence is **how** you release: expose a change to a small share of users first, compare them with everyone else, and undo it quickly when it hurts.

The main strategies:

- **Rolling update**: replace servers a few at a time. Simple, but by the time you notice a problem, much of the fleet may be updated.
- **Blue-green**: run the new version (green) beside the old (blue), switch all traffic at once, and switch back if needed. Fast rollback, but everyone gets the change at the same moment.
- **Canary**: send a small share of traffic (say 5 or 10%) to the new version, compare its metrics with the rest, and widen in steps (10%, 25%, 50%, 100%) only while it looks healthy. The Google SRE Workbook describes canarying as a partial, time-limited deployment followed by an evaluation that decides whether to continue.
- **Feature flags**: ship the code turned off, then turn it on for some users or tenants without deploying (exercise 3). Ideal for prompt versions and model switches.
- **Shadow traffic**: send a copy of real requests to the new version, discard its answers, and compare them with the current version's offline. Users see nothing; you learn how the new model or prompt behaves on real inputs. Useful before a canary for big model changes.

## Deep dive

**Comparing canary with control.** Compare the canary population with the baseline population measured over the same period, not with yesterday: traffic and provider latency change through the day. Choose a small set of metrics that reflect what users feel and that the change could affect. For an AI service:

- error rate and p95 latency (as for any service);
- thumbs-down rate or other feedback (Module 5.4), once there are enough ratings to mean something;
- an automatic grader's score on a sample of replies (Module 5.2), the only fast signal for "answers got worse but nobody complained yet";
- cost per request (Module 6.2), because a prompt change can double it silently.

**Enough evidence before judging.** With 30 requests, one error is 3%. Rules need a minimum sample before they promote, and the rules themselves should be written down and automated, not judged by eye at 6 p.m. on a Friday. But an obvious crash should not wait for the sample: an emergency rule rolls back as soon as there is a small amount of very bad evidence. The project's canary rules follow exactly this shape.

**Thresholds as differences.** "Error rate above 2%" fails on a day the provider is struggling for everyone. "Error rate more than 1 point above the baseline's" asks whether the *change* made it worse, which is the question.

**Rollback must be fast and boring.** Keep the previous version deployed or ready, and make rollback one command or automatic. Practise it. A rollback that requires a new build, a code review and a 45-minute pipeline is not a rollback.

**What an image rollback cannot undo.**

- **Database schema changes.** If the new version dropped a column, the old version breaks when you roll back. Use the **expand and contract** pattern: first release a version that works with both the old and new schema (add the new column, write to both); later, once nothing uses the old one, remove it in a separate release.
- **Data written by the new version**: messages, feedback, cache entries in a new format. The old version must tolerate them.
- **An index rebuilt with a new embedding model.** Keep the old index until the new one has proven itself, and make the index version part of the release (lesson 5).
- **A provider's model update** that you did not choose. Pin model versions where the provider allows it, and treat a forced upgrade as a release with its own eval run.

## Technical example

Decide at each checkpoint of a canary, using differences from the baseline and a minimum sample:

```python
def decide(base, canary, min_requests=500):
    err = lambda m: m["errors"] / m["requests"]
    if canary["requests"] >= 50 and err(canary) > 0.05:
        return "rollback (emergency)"
    if canary["requests"] < min_requests:
        return "hold"
    if err(canary) - err(base) > 0.01:
        return "rollback (errors)"
    if canary["p95_ms"] > 1.2 * base["p95_ms"]:
        return "rollback (latency)"
    return "promote"

base = {"requests": 5400, "errors": 27, "p95_ms": 4180}
checkpoints = [
    {"requests": 60, "errors": 2, "p95_ms": 4000},
    {"requests": 400, "errors": 3, "p95_ms": 4150},
    {"requests": 600, "errors": 4, "p95_ms": 4100},
    {"requests": 600, "errors": 12, "p95_ms": 4200},
    {"requests": 600, "errors": 3, "p95_ms": 5300},
]
for c in checkpoints:
    print(c, "->", decide(base, c))
```

It prints:

```text
{'requests': 60, 'errors': 2, 'p95_ms': 4000} -> hold
{'requests': 400, 'errors': 3, 'p95_ms': 4150} -> hold
{'requests': 600, 'errors': 4, 'p95_ms': 4100} -> promote
{'requests': 600, 'errors': 12, 'p95_ms': 4200} -> rollback (errors)
{'requests': 600, 'errors': 3, 'p95_ms': 5300} -> rollback (latency)
```

Two early errors in 60 requests are 3.3%, under the emergency line, so the rollout holds rather than panicking. The project adds two more rules, for user feedback and the grader's score.

## Real-life scenario

A legal assistant's team released a new prompt to all users at 4 p.m. on a Thursday. Errors and latency were fine. By Friday morning, lawyers had flagged 40 answers that cited the wrong jurisdiction; the new prompt had dropped one sentence of instructions. The fix was a one-line revert, but trust took weeks to rebuild. Afterwards, prompt changes went out behind a flag to 5% of users with a grader that checked citations on a sample of replies, and the release rules rolled back automatically if the grader's score fell by more than two points.

**What if** they had only watched errors and latency in the canary? The same prompt would have passed: nothing crashed and nothing was slow. For AI changes, quality has to be one of the canary's metrics.

## Common mistakes

- Releasing to everyone at once because "the tests passed".
- Comparing the canary with yesterday instead of with the baseline now.
- Judging a canary on a few dozen requests, or by eye.
- Watching only errors and latency for a change that affects answer quality.
- Schema changes that make rollback impossible.
- A rollback procedure nobody has practised.

## Check yourself

1. When would you choose shadow traffic over a canary?
2. Why compare with the baseline over the same period rather than with a fixed threshold?
3. Why does a canary need both a minimum sample and an emergency rule?
4. Describe the expand and contract pattern for renaming a column.
