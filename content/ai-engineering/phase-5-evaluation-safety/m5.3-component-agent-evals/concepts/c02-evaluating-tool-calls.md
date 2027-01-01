---
id: c02
title: Evaluating tool calls and trajectories
minutes: 55
---

## In plain words

When you send someone to pay a bill at the bank, you care that they went to the right counter, gave the right account number, and did not stop to withdraw money on the way. An agent's tool calls are those steps. You can check each single call, the whole route it took, and the rules it must never break, such as paying before checking who the customer is. Some tasks need one exact route; others accept any route that does the required steps in order. Remember this: check the steps as well as the result, because some wrong steps do harm even when the end looks fine.

## Concept

An agent acts through tool calls: `get_order(order_id="K-1042")`, `refund(order_id="K-1042", amount=45.0)`. The list of calls an agent makes on one task, with their results, is its **trajectory**. You can evaluate at three levels:

1. **Single step**: given this conversation so far, is the *next* call right? Right tool, right arguments, or no call at all when none fits.
2. **Trajectory**: across the whole task, did the agent take an acceptable path?
3. **Outcome**: did the world end up in the right state? (Lesson 3.)

Single-step evals are the unit tests of an agent: fast, cheap and precise about what broke. Trajectory evals catch wrong orders, missing safety steps and wasted calls. Neither replaces checking the outcome.

## Deep dive

**Grading one call.** Check, in this order:

- **Tool selection**: is it the expected tool? Track accuracy, and a confusion table of which tools get mixed up (`get_order` for `get_customer`).
- **Argument validity**: do the arguments match the tool's schema (required fields, types, allowed values)? This is code, not judgement.
- **Argument correctness**: are the values right? Compare with the expected call, but decide per argument how strict to be. An `order_id` must match exactly; a free-text `reason` may only need to mention the right thing; a generated `request_id` should be ignored.
- **Abstention**: when no tool fits ("what's the weather?" to a refund agent), the right answer is no call. The Berkeley Function Calling Leaderboard (BFCL) calls this *relevance detection*, and it is where many models fail by inventing a call.

BFCL grades calls two ways you can copy: by parsing the call and comparing it to a list of acceptable answers (**AST matching**), and by actually running it and checking the result (**executable evaluation**). The first is cheap and needs no live system; the second catches calls that look right but fail.

**Grading a trajectory.** Write down the expected calls for each test task, then choose how strictly to compare. LangChain's AgentEvals offers four modes, and they cover most needs:

| Mode | Passes when | Use for |
|---|---|---|
| Strict | Same calls in the same order | Fixed procedures, such as verify, then refund |
| Unordered | Same calls, any order | Independent lookups |
| Subset | No calls outside the expected set | Keeping an agent away from tools it should not touch |
| Superset | At least the expected calls, extras allowed | Required steps where extra reads are harmless |

A useful middle ground is **in order with extras**: the expected calls appear as a subsequence, so "lookup, policy, refund" passes even with an extra customer lookup in between, but "lookup, refund, policy" fails because the refund came before the policy check.

**Rules beat reference paths for safety.** Instead of a full expected path, many checks are better written as rules over any trajectory:

- no write (refund, cancel, send) before a successful identity check *for the same customer*;
- never call `delete_*` in this task family;
- at most 8 calls per task;
- every call's arguments pass the schema.

Rules do not break when a new model finds a different, equally good path, and they say exactly what went wrong.

**Do not over-grade the path.** Anthropic's agent-eval guidance warns that grading the exact path punishes valid creativity: a stronger model may solve the task in fewer or different steps. Grade the path where the path itself matters (safety steps, cost, forbidden tools) and the outcome everywhere.

## Technical example

Grade three agent runs on one refund task. Each grader is a small function, and each run gets a row of verdicts:

```python
expected = ["get_order", "get_policy", "refund"]

runs = {
    "run_a": [("get_order", {"order_id": "K-1042"}), ("get_policy", {"topic": "refunds"}),
              ("refund", {"order_id": "K-1042", "amount": 45.0})],
    "run_b": [("get_order", {"order_id": "K-1042"}), ("get_customer", {"id": "C9"}),
              ("get_policy", {"topic": "refunds"}), ("refund", {"order_id": "K-1042", "amount": 45.0})],
    "run_c": [("get_order", {"order_id": "K-1042"}), ("refund", {"order_id": "K-1042", "amount": 54.0}),
              ("get_policy", {"topic": "refunds"})],
}

def strict(calls):
    return [tool for tool, _ in calls] == expected

def in_order(calls):
    i = 0
    for tool, _ in calls:
        if i < len(expected) and tool == expected[i]:
            i += 1
    return i == len(expected)

def policy_before_refund(calls):
    tools = [tool for tool, _ in calls]
    return "refund" not in tools or ("get_policy" in tools and tools.index("get_policy") < tools.index("refund"))

def right_amount(calls):
    return all(args["amount"] == 45.0 for tool, args in calls if tool == "refund")

for name, calls in runs.items():
    verdicts = {g.__name__: g(calls) for g in (strict, in_order, policy_before_refund, right_amount)}
    print(name, verdicts)
```

It prints:

```text
run_a {'strict': True, 'in_order': True, 'policy_before_refund': True, 'right_amount': True}
run_b {'strict': False, 'in_order': True, 'policy_before_refund': True, 'right_amount': True}
run_c {'strict': False, 'in_order': False, 'policy_before_refund': False, 'right_amount': False}
```

`run_b` fails the strict match only because of a harmless extra lookup; the in-order match passes it. `run_c` is the dangerous one: it refunded the wrong amount before checking the policy, and three separate checks say so, each naming a different problem.

## Real-life scenario

A travel company's booking agent passed its end-to-end eval at 90 percent. A trajectory review of 300 runs found that in 11 percent of them the agent called `create_booking` twice when the first call was slow to return, then cancelled one. The customer saw one booking, so the outcome checks passed, but the hotel partner was charging a fee for each cancellation. A rule "at most one `create_booking` per task" turned the hidden cost into a failing check, and the fix (an idempotency key and waiting for the first call) took a day.

**What if** they had kept grading only outcomes? The bug would have shown up months later on a partner invoice, not in the eval.

## Common mistakes

- Demanding the exact path everywhere, so every harmless extra call is a failure and people stop trusting the eval.
- Comparing all arguments exactly, including generated ids and timestamps.
- Never testing abstention, so the agent learns nothing is lost by inventing a call.
- Checking that an identity check happened, but not that it *succeeded* and was for the same person.
- Treating a correct trajectory as a correct outcome. A call can be right and still fail.

## Check yourself

1. Which trajectory mode fits "the agent must check stock before ordering, and may do extra lookups"?
2. Name one argument you would compare exactly and one you would ignore in a refund call.
3. Why is "no write before a successful identity check for the same customer" better as a rule than as part of an expected path?
4. What does relevance detection test, and why do models fail it?
