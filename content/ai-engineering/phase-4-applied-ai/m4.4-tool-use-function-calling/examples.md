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
