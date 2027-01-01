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

## Example 6. Did the new chunking hurt retrieval?

Answers got worse after a change to chunking. Before touching the prompt, score the retriever alone on four golden questions, each with the one chunk a person marked relevant (lesson 1 and exercise 1).

```python
golden = {   # question: the chunk a person marked relevant
    "refund time": "policy-7", "opened headphones": "returns-3",
    "charged twice": "billing-2", "delivery to Kano": "delivery-9",
}
runs = {
    "old chunking": {"refund time": ["policy-7", "faq-1"], "opened headphones": ["faq-2", "returns-3"],
                     "charged twice": ["billing-2"], "delivery to Kano": ["delivery-1", "delivery-9"]},
    "new chunking": {"refund time": ["faq-1", "faq-4"], "opened headphones": ["returns-3"],
                     "charged twice": ["faq-9", "billing-2"], "delivery to Kano": ["delivery-2", "faq-3"]},
}
for name, results in runs.items():
    hits, rr = 0, 0.0
    for q, relevant in golden.items():
        ranked = results[q][:5]
        hits += relevant in ranked
        rr += 1 / (ranked.index(relevant) + 1) if relevant in ranked else 0
    print(f"{name}: recall@5 {hits / len(golden):.2f}, MRR {rr / len(golden):.2f}")
```

It prints:

```text
old chunking: recall@5 1.00, MRR 0.75
new chunking: recall@5 0.50, MRR 0.38
```

The new chunking finds the right chunk for only half the questions, and lower in the list when it does. The generator never had a chance on the other half.

**Scenario.** *The team was about to rewrite the answer prompt.* These two lines say the regression started one step earlier. Roll back the chunking, or fix it, and measure again before anyone touches the prompt.

*What if...?* recall@5 stayed at 1.00 but MRR fell? The right chunk is still there, only lower. That matters if the prompt keeps just the top two chunks, and hardly at all if it keeps five.

## Example 7. Unit tests for the next step

Single-step cases (lesson 2 and exercise 6 of this module): for each message, the one call the agent should make next, or no call. The agent here is a plain function standing in for the model.

```python
def agent(message):
    """A stand-in for the model's next-step choice."""
    if "order" in message:
        return {"tool": "get_order", "args": {"order_id": message.split()[-1]}}
    if "refund" in message:
        return {"tool": "get_policy", "args": {"topic": "refund"}}
    return None


cases = [   # message, the expected next call (None: no call at all)
    ("where is my order K-1042", {"tool": "get_order", "args": {"order_id": "K-1042"}}),
    ("where is my order K-1042?", {"tool": "get_order", "args": {"order_id": "K-1042"}}),
    ("how long does a refund take", {"tool": "get_policy", "args": {"topic": "refund"}}),
    ("thank you, that is all", None),
    ("I was charged twice", {"tool": "get_payments", "args": {}}),
    ("no refund needed, just saying hi", None),
]
for message, expected in cases:
    got = agent(message)
    if expected is None:
        verdict = "ok (no call)" if got is None else "should not call a tool"
    elif got is None:
        verdict = "missed call"
    elif got["tool"] != expected["tool"]:
        verdict = "wrong tool"
    else:
        verdict = "ok" if got["args"] == expected["args"] else f"wrong args {got['args']}"
    print(f"{message!r:36} {verdict}")
```

It prints:

```text
'where is my order K-1042'           ok
'where is my order K-1042?'          wrong args {'order_id': 'K-1042?'}
'how long does a refund take'        ok
'thank you, that is all'             ok (no call)
'I was charged twice'                missed call
'no refund needed, just saying hi'   should not call a tool
```

Six cases find four different kinds of mistake, and each line says which one. The question mark that ends up in the order id is the kind of bug that end-to-end checks report only as "lookup failed".

**Scenario.** *The agent passes every trajectory test.* Those tests had no case where the right answer was "no tool at all", and no message that ended in punctuation. Single-step cases are cheap enough to add one for every bug you find.

*What if...?* you only counted the "ok" lines? Three of six sounds like a coin toss. The breakdown tells you it is one parsing bug, one missing intent and one keyword rule that is too eager, three small fixes.

## Example 8. Same average, different reliability

Two agents each succeed in 75 percent of their runs: 8 runs on each of four tasks. The steady one succeeds 6 times on every task; the moody one always succeeds on two tasks and half the time on the other two (lesson 4 and exercise 4).

```python
from math import comb


def pass_at_k(n, c, k):
    return 1 - comb(n - c, k) / comb(n, k)


def pass_hat_k(n, c, k):
    return comb(c, k) / comb(n, k)


agents = {"steady": [6, 6, 6, 6], "moody": [8, 8, 4, 4]}   # successes out of 8 runs, per task
for name, successes in agents.items():
    mean = sum(successes) / (8 * len(successes))
    at3 = sum(pass_at_k(8, c, 3) for c in successes) / len(successes)
    hat3 = sum(pass_hat_k(8, c, 3) for c in successes) / len(successes)
    print(f"{name:6}: per run {mean:.0%}, pass@3 {at3:.0%}, pass^3 {hat3:.0%}")
```

It prints:

```text
steady: per run 75%, pass@3 100%, pass^3 36%
moody : per run 75%, pass@3 96%, pass^3 54%
```

Per run they are the same. pass@3 says that with three tries both nearly always get there. pass^3, three successes in a row, is where they differ, and here the moody agent does better, because half of its tasks never fail.

**Scenario.** *You must pick one for a support line where every reply reaches a customer.* pass^3 is the number that fits, but look per task too: the moody agent is perfect on two tasks and unreliable on two. Fixing those two may be easier than making every task a little better.

*What if...?* you had run each task only once? Both agents would show about 75 percent and nothing else. Repeated runs are what make the spread, and so the right choice, visible.
