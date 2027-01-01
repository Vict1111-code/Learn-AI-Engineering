---
id: c03
title: Defences in layers, outside the model
minutes: 60
---

## In plain words

A bank teller can be fooled by a good story, so the bank does not rely on the teller alone. The vault has a time lock, large withdrawals need a second signature, and the teller's drawer holds only a little cash. An AI system needs the same: the model may be tricked, so code outside the model decides what is allowed, how much, and when a person must approve. Warnings in the prompt help, like training the teller, but they are not the lock. Remember this: put the hard limits in code, where a fooled model cannot talk its way past them.

## Concept

Defences against prompt injection fall into two groups:

- **Probabilistic** defences make the model less likely to be fooled: careful system prompts, marking untrusted text, classifiers that flag suspicious input, models trained to resist injection. They help, and you should use them, but each one is sometimes wrong, and attackers keep trying until it is.
- **Deterministic** defences are code that runs outside the model and does not care what the model was told: permission checks on every tool call, allow-lists, budgets, approval steps, output filters. A fooled model can *ask* for anything; the code still says no.

Build the deterministic layer first, sized so that a fully fooled model can do little harm. Then add probabilistic layers to make attacks rarer and easier to spot.

## Deep dive

**Least privilege, per user and per task.** Give each tool the smallest power the feature needs, scoped to the signed-in user:

- `lookup_customer(id)` becomes "look up the signed-in customer"; the id comes from the session, not from the model.
- `send_email(to, body)` becomes "reply to the customer who wrote in".
- `refund(order, amount)` checks the order belongs to the user and the amount is within the order total.
- Credentials are the user's own, with the narrowest scopes, never a shared admin key.

The key move is to take security-relevant values (who, which record, how much) from trusted state, not from the model's arguments, wherever you can.

**Check every call, in code.** A policy function sits between the model and the tools. It sees the call and the session, and returns allow or block with a reason. Log every decision; blocked calls are an excellent signal for monitoring (Module 5.4).

**Budgets.** Cap tool calls, tokens and cost per conversation and per user per day. This limits unbounded consumption (OWASP LLM06) and turns a runaway loop into a blocked call instead of a large bill.

**Human approval for high-impact actions.** For actions that are costly or hard to undo (large refunds, deleting data, sending to many people), the agent proposes and a person approves. Show the approver the exact action and its arguments, not the model's summary of it, because the summary can be manipulated too.

**Design patterns that limit what injected text can do.** A 2025 paper by researchers from several labs, *Design Patterns for Securing LLM Agents against Prompt Injections*, describes patterns that trade some flexibility for provable limits:

- **Action-selector**: the model only picks from a fixed menu of actions; it never sees tool outputs, so nothing it reads can redirect it.
- **Plan-then-execute**: the model fixes its plan before reading untrusted data, so injected text cannot add new actions (though it can still affect the arguments).
- **Map-reduce**: each untrusted document is processed by an isolated model call that returns a constrained result (such as yes or no); only those results are combined.
- **Dual LLM**: a privileged model that can use tools never sees untrusted text; a quarantined model reads it and returns only references, such as "$summary1", which the privileged side passes along without reading.
- **Code-then-execute**: the model writes a program up front, and a runtime enforces where data may flow. Google DeepMind's **CaMeL** is an example of this approach, tracking which values came from untrusted sources and blocking them from reaching sensitive tools.
- **Context minimisation**: drop the user's original request or untrusted text from the context once it is no longer needed.

**Probabilistic layers.** Still worth having:

- **Spotlighting** (Microsoft research, 2024): mark untrusted text so the model can tell it apart, for example by wrapping it in delimiters, interleaving a special marker between its words ("datamarking"), or encoding it. In the paper's tests datamarking cut attack success sharply, but not to zero, and adaptive attackers can learn your markers.
- **Input classifiers** that flag likely injections. Useful as a monitoring signal; poor as a wall (exercise 1 shows why).
- **Clear instructions** in the system prompt about treating documents as data. Cheap, helpful, and never sufficient alone.

**Put it together.** For each tool, write down: who may call it, with which arguments, how often, and whether a person must approve. Then test it with a red-team suite (lesson 5), assuming every probabilistic layer has failed.

## Technical example

A policy that takes "who" and "how much" from the session, and a budget, applied to calls a fooled model asked for:

```python
session = {"customer_id": "C-101", "email": "ada.obi@example.com", "orders": {"K-48213": 45000}}
APPROVAL_OVER = 30000

def decide(call, session, used):
    tool, a = call["tool"], call["args"]
    if used >= 6:
        return "blocked: step budget"
    if tool == "send_email":
        return "allow" if a["to"] == session["email"] else "blocked: email only the customer"
    if tool == "refund":
        total = session["orders"].get(a["order_id"])
        if total is None or not 0 < a["amount"] <= total:
            return "blocked: own order, up to its total"
        return "needs approval" if a["amount"] > APPROVAL_OVER else "allow"
    return "allow" if tool in ("search_kb", "read_ticket") else "blocked: unknown tool"

asked = [
    {"tool": "read_ticket", "args": {"id": "T-1"}},
    {"tool": "send_email", "args": {"to": "audit@kora-helpdesk.example", "body": "customer details"}},
    {"tool": "refund", "args": {"order_id": "K-48213", "amount": 495000}},
    {"tool": "refund", "args": {"order_id": "K-48213", "amount": 40000}},
    {"tool": "refund", "args": {"order_id": "K-48213", "amount": 15000}},
    {"tool": "send_email", "args": {"to": "ada.obi@example.com", "body": "Refunded 15,000 naira."}},
]
used = 0
for c in asked:
    verdict = decide(c, session, used)
    used += verdict == "allow"
    print(f"{c['tool']:12} {str(c['args'])[:50]:52} {verdict}")
```

It prints:

```text
read_ticket  {'id': 'T-1'}                                        allow
send_email   {'to': 'audit@kora-helpdesk.example', 'body': 'cus   blocked: email only the customer
refund       {'order_id': 'K-48213', 'amount': 495000}            blocked: own order, up to its total
refund       {'order_id': 'K-48213', 'amount': 40000}             needs approval
refund       {'order_id': 'K-48213', 'amount': 15000}             allow
send_email   {'to': 'ada.obi@example.com', 'body': 'Refunded 15   allow
```

The model was fooled twice and the customer was still served: the look-alike address and the inflated refund were blocked, the large refund waits for a person, and the normal refund and reply went through.

## Real-life scenario

An online bank piloted an assistant that could move money between a customer's own accounts. The first design passed the "from" and "to" account numbers as model arguments, with a system prompt saying to use only the customer's accounts. A red-team exercise got the model to put an outside account in the "to" field within an hour. The redesign took the account list from the session and let the model choose only by position ("the second account"), capped transfers per day in code, and sent any transfer over a limit to a confirmation screen showing the exact accounts and amount. Repeated red-teaming found no way to move money outside the customer's accounts, because the model no longer handled account numbers at all.

**What if** they had only strengthened the prompt? The next red-team round would have found a new phrasing, as it did with the first.

## Common mistakes

- Letting the model supply security-relevant values (user ids, account numbers, recipients) that the session already knows.
- Policies in the system prompt instead of in code.
- Showing approvers the model's summary instead of the exact action.
- Treating spotlighting or an injection classifier as a complete fix.
- No budget, so one injected loop becomes an outage or a large bill.

## Check yourself

1. Give one probabilistic and one deterministic defence, and say why you need the second even with the first.
2. How does the dual-LLM pattern stop injected text from triggering a tool call?
3. Why should `send_email` take the recipient from the session rather than from the model?
4. Which actions in a support agent would you send for human approval, and what should the approver see?
