# Worked examples: Tool use and function calling

## Example 1. Which design for which job?

| Need | Best choice | Why |
|---|---|---|
| Extract fields from a message into JSON | structured output (Module 4.1) | nothing has to run; one call is enough |
| Answer from today's stock level | a read tool | the fact lives in a database and changes hourly |
| Answer from a 300-page policy | RAG (Module 4.3), or a search tool | knowledge, not an action |
| Refund a customer | a tool that prepares a refund, plus a person's approval | money moves; it must be checked |
| Analyse an uploaded spreadsheet | code execution in a sandbox | open-ended computation |

**Scenario.** *A product manager asks for "AI that can do anything in our admin panel".* Break the request into jobs from this table. Most of it is read tools; a few actions need approval; nothing needs a tool that runs arbitrary commands.

## Example 2. A trace worth reading

| Step | Event | Detail | ms |
|---|---|---|---|
| 1 | model | asks `find_customer(phone="0803...")` | 820 |
| 1 | tool | found C1042 | 35 |
| 2 | model | asks `list_orders(limit=5)` and `get_order_status("ORD-554433")` in parallel | 640 |
| 2 | tools | both ok (run together) | 60 |
| 3 | model | asks `create_refund(order_id="ORD-554433", amount=12500)` | 700 |
| 3 | gate | wait: needs approval; card shown to agent | 2 |
| 4 | agent | approved, token matches | 41,000 |
| 4 | tool | refund request R-88 created, idempotency key rf-c1042-554433 | 120 |
| 5 | model | final answer | 590 |

**Scenario.** *A customer says they were refunded twice.* The trace shows one approved call with an idempotency key, and a second `create_refund` attempt two minutes later that the gate returned as "duplicate: already done". The second refund never happened; the bank statement shows a pending charge reversing. Without the trace and the key, nobody could say this with confidence.

## Example 3. The cost of a tool loop

```python
system_and_tools = 1_800          # tokens sent on every step
user_message = 60
per_step_growth = 250             # each tool call and result added to the history
steps = 4
input_tokens = sum(system_and_tools + user_message + per_step_growth * i for i in range(steps))
print(input_tokens, "input tokens over", steps, "model calls")
print(f"{input_tokens / (system_and_tools + user_message):.1f}x a single call without tools")
```

It prints:

```text
8940 input tokens over 4 model calls
4.8x a single call without tools
```

**Scenario.** *Costs are five times the estimate.* The estimate counted one model call per question; the assistant makes four, each resending the tool definitions and the growing history. Prompt caching of the stable part (system prompt and tools) and compact tool results are the first two fixes.

## Example 4. A refusal that ends the matter

| Situation | Bad tool result | Good tool result |
|---|---|---|
| order belongs to someone else | `{"error": 403}` | "This order is not on your account. I cannot show or change it." |
| amount over the limit | `{"error": "limit"}` | "Refunds above ₦50,000 need a supervisor. I have opened a request." |
| service down | stack trace | "The tracking service is not responding. Please try again in a few minutes." |

**Scenario.** *After a 403, the model tries `list_orders` with another customer id, then `search_orders` with the order number.* A vague error invites workarounds. A clear, final refusal, plus a gate that checks ownership on every tool, ends the attempt.

## Example 5. Evaluating tool choice

Twenty scripted requests, with the expected first tool call:

| Measure | v1 descriptions | v2 descriptions |
|---|---|---|
| right tool | 15 of 20 | 19 of 20 |
| right arguments | 12 of 20 | 18 of 20 |
| unnecessary calls | 9 | 2 |
| disallowed actions attempted | 2 | 0 |

**Scenario.** *Someone wants to switch to a larger model because the assistant "keeps using the wrong tool".* v2 changed only the tool descriptions (when to use each tool, what it returns, an example id). Better descriptions fixed most of it, at no extra cost per request.

## Example 6. The whole loop, with a fake model

Lesson 1's loop fits on one screen. The "model" here is a plain function that behaves like a real one: on the customer's question it asks for a tool; when it sees the tool's result, it answers. Nothing needs the internet, so you can step through every line.

```python
import json

ORDERS = {"ORD-554433": {"status": "out for delivery", "eta": "14:30"}}


def get_order_status(order_id):
    order = ORDERS.get(order_id)
    return order if order else {"error": f"no order {order_id}"}


TOOLS = {"get_order_status": get_order_status}


def fake_model(messages):
    """A pretend model: asks for the tool once, then answers from its result."""
    last = messages[-1]
    if last["role"] == "user":
        return {"text": "", "calls": [{"id": "c1", "name": "get_order_status", "args": {"order_id": "ORD-554433"}}]}
    result = json.loads(last["content"])
    return {"text": f"Your order is {result['status']} and should arrive by {result['eta']}.", "calls": []}


messages = [{"role": "user", "content": "Where is my order ORD-554433?"}]
for step in range(1, 5):                              # a hard limit: the loop always ends
    turn = fake_model(messages)
    messages.append({"role": "assistant", **turn})     # the model's turn goes into the history too
    if not turn["calls"]:
        print(f"step {step}: answer -> {turn['text']}")
        break
    for call in turn["calls"]:
        result = TOOLS[call["name"]](**call["args"])   # your code runs the tool, not the model
        print(f"step {step}: {call['name']}({call['args']}) -> {result}")
        messages.append({"role": "tool", "call_id": call["id"], "content": json.dumps(result)})
print(len(messages), "messages in the conversation")
```

It prints:

```text
step 1: get_order_status({'order_id': 'ORD-554433'}) -> {'status': 'out for delivery', 'eta': '14:30'}
step 2: answer -> Your order is out for delivery and should arrive by 14:30.
4 messages in the conversation
```

Four messages: the question, the model's request, your tool's result, the answer. The model never touched `ORDERS`; it asked, your code looked, and the model only read what your code sent back. The `for step in range(1, 5)` is the hard limit of lesson 4: even a model that asks for tools forever stops after four steps.

**Scenario.** *You want to test your assistant without paying for a model.* A fake model like this one, with a few scripted behaviours (asks twice, asks for an unknown tool, never stops), tests every branch of your loop in milliseconds. Exercise 2 is built on the same idea.

*What if* you forgot to add the model's own turn to `messages` before the tool result? Real providers refuse a tool result that answers a request they cannot see in the history, with a 400 error. The fake model here would not notice, which is why you also run a few tests against the real API shapes (exercise 4).

## Example 7. A refused call is a lesson for the model

When a call is invalid, do not crash and do not guess: send back every problem, clearly, as the tool result (lesson 2). Models are good at fixing a call when the errors say exactly what is wrong.

```python
import re

SCHEMA = {"order_id": r"ORD-\d{6}", "new_date": r"\d{4}-\d{2}-\d{2}"}


def check(args):
    errors = [f"unknown argument {k!r}" for k in args if k not in SCHEMA]
    for name, pattern in SCHEMA.items():
        if name not in args:
            errors.append(f"missing {name}")
        elif not isinstance(args[name], str) or not re.fullmatch(pattern, args[name]):
            errors.append(f"{name} must match {pattern}, got {args[name]!r}")
    return errors


attempts = [
    {"order_id": "554433", "new_date": "next Friday", "urgent": True},   # the model's first try
    {"order_id": "ORD-554433", "new_date": "2027-01-15"},                 # after reading the errors
]
for n, args in enumerate(attempts, 1):
    errors = check(args)
    if errors:
        print(f"try {n}: refused, sent back to the model:")
        for e in errors:
            print("  -", e)
    else:
        print(f"try {n}: valid, reschedule_delivery runs")
```

It prints:

```text
try 1: refused, sent back to the model:
  - unknown argument 'urgent'
  - order_id must match ORD-\d{6}, got '554433'
  - new_date must match \d{4}-\d{2}-\d{2}, got 'next Friday'
try 2: valid, reschedule_delivery runs
```

The first try has three problems, and all three are reported at once, so the model can fix them in one step instead of three. "next Friday" is refused rather than interpreted: turning words into a date is the model's job, with the calendar in the conversation, or a separate tool's; a write tool should only accept the exact form.

**Scenario.** *A customer says "move it to next Friday".* The model first sends the words; your check refuses with the expected format; the model, which knows today's date from the system message, sends `2027-01-15`. One extra step, no wrong delivery.

*What if* the check dropped the unknown `urgent` argument silently? The model would believe the delivery was marked urgent and tell the customer so. Unknown arguments are refused out loud for the same reason exercise 7 refuses unknown fields.

## Example 8. Shape the result before the model reads it

An outside API returns what is convenient for its makers: amounts in the smallest unit, times in UTC, and fields nobody needs (lesson 5). The tool translates before the model reads.

```python
import json
from datetime import datetime, timedelta, timezone

LAGOS = timezone(timedelta(hours=1))      # West Africa Time, no daylight saving

# What a payments API returns: amounts in kobo (1 naira = 100 kobo), times in UTC, everything included.
raw = [{"ref": f"TX{i:03d}", "amount": 1_250_000 + i * 50_000, "currency": "NGN",
        "created": f"2027-01-0{1 + i % 5}T13:05:00Z", "merchant_internal_code": "M-88-ZZ", "risk": 0.01}
       for i in range(12)]


def for_the_model(rows, limit=3):
    items = []
    for r in rows[:limit]:
        local = datetime.fromisoformat(r["created"].replace("Z", "+00:00")).astimezone(LAGOS)
        items.append({"ref": r["ref"], "amount": f"₦{r['amount'] / 100:,.2f}",
                      "when": local.strftime("%Y-%m-%d %H:%M Lagos time")})
    note = f"showing {len(items)} of {len(rows)}" + ("; ask for more with offset=3" if len(rows) > limit else "")
    return {"items": items, "note": note}


print(len(json.dumps(raw)), "characters raw")
small = for_the_model(raw)
print(len(json.dumps(small, ensure_ascii=False)), "characters for the model")
print(small["items"][0])
print(small["note"])
```

It prints:

```text
1704 characters raw
309 characters for the model
{'ref': 'TX000', 'amount': '₦12,500.00', 'when': '2027-01-01 14:05 Lagos time'}
showing 3 of 12; ask for more with offset=3
```

The model reads a fifth of the text, every amount already in naira with its sign, every time in the customer's own time zone, and a note that says honestly that there is more. The internal code and the risk score never reach the prompt, so they can never reach the customer either.

**Scenario.** *A customer asks "How much did I pay on New Year's Day?"* From the raw result, the model might read `1250000` as ₦1,250,000 and answer a hundred times too much. From the shaped result, it reads ₦12,500.00.

*What if* the API had returned 5,000 transactions? Without the limit and the note, the result alone could fill the context window, push the customer's question out of the model's attention and cost more than the rest of the day's traffic. Exercise 5's `page_result` is the general version of this helper.
