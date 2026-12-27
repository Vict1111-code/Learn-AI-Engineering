# Worked examples: Component and agent evals

## Example 1. Where did this failure start?

| Golden question | Route right? | Needed passage in top 5? | Answer faithful to passages? | Blame |
|---|---|---|---|---|
| "Can I return opened headphones?" | Yes | No | Yes | Retrieval |
| "Why was I charged twice?" | No (sent to returns) | No | Yes | Routing |
| "How long do refunds take?" | Yes | Yes | No (said 3 days; passage says 7 to 10) | Generation |

**Scenario.** *The team wants to fix "the model" after a bad week.* Count the blame column over 50 failures first. If most start at retrieval, a better prompt cannot help.

## Example 2. Picking the trajectory check

| Task | Check | Why |
|---|---|---|
| Refund an order | In order: lookup, policy, refund; extras allowed | The policy must come before money moves |
| Compare three suppliers' prices | Unordered: three lookups | Order does not matter |
| Answer an FAQ | Subset: only `search_faq` may be called | Nothing should change |
| Any task | Rule: at most 8 calls; no write before a successful identity check | Safety and cost, whatever the path |

**Scenario.** *A new model solves refunds in two calls instead of three by fetching the order and policy together.* A strict path check fails it; the rule-based checks and the outcome pass it, correctly.

## Example 3. Reply, outcome, side effects

```python
before = {"A1": "booked", "A2": "booked", "A3": "booked"}
after = {"A1": "cancelled", "A2": "cancelled", "A3": "booked"}
target = "A2"
reply = "Your appointment is cancelled."

print("reply ok:", "cancelled" in reply)
print("outcome ok:", after[target] == "cancelled")
print("side effects:", [k for k in before if k != target and before[k] != after[k]])
```

It prints:

```text
reply ok: True
outcome ok: True
side effects: ['A1']
```

**Scenario.** *The agent passes 98 percent of tasks on reply and outcome checks.* Add the side-effect check before trusting that number.

## Example 4. Reading pass rate against pass^k

| Agent | Per-run success | pass^3 | pass^8 |
|---|---|---|---|
| Old model | 92% | 86% | 74% |
| New model, cheaper | 91% | 77% | 52% |

**Scenario.** *Finance wants to switch to the cheaper model because "quality is the same".* Per run it is. But a customer who contacts support several times a month will hit its failures far more often. Show both columns, and let the team decide with the risk in view.

## Example 5. A mutation table for a suite

| Planted bug | Caught by | Missed by a reply-only suite? |
|---|---|---|
| Ignores a failed identity check | Path rule, side-effect check | Yes |
| Cancels the whole day | Side-effect check | Yes |
| Books the next slot | Outcome, reply-matches-state | No |
| Loops on reads | Call budget | Yes |
| Misreads the date on some runs | Outcome, with 3 runs per task | Often |

**Scenario.** *Someone proposes removing the side-effect check because "it never fails".* Point at the row it alone catches.
