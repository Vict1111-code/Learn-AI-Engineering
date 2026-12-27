# Project: A Support Assistant With Safe Tools

## The real problem

An online shop wants its support assistant to do more than answer questions: look up a customer's orders, move a delivery, and start a refund. Each of those is easy to wire to a model, and each can go badly wrong: the wrong customer's orders shown, a delivery moved a year ahead, a refund paid twice, or a customer talking the assistant into refunding everything. The shop needs an assistant that is genuinely useful **and** provably safe: every call validated, every action checked against the signed-in customer, every refund approved by a person, and every step traced.

## What you get

From the project files:

- `fake_shop.py`: a synthetic shop with customers, orders (amounts in kobo), help articles and refunds, with functions you wrap as tools. It can be told to fail the next call of a function.
- `fake_tool_model.py`: a scripted model for offline tests, and a realistic manipulation message.

## What you build

A Python package `shopbot` (any name is fine) and a command-line chat for an agent who supervises the assistant.

### Part A: tools

- At least five tools: `find_customer`, `list_orders`, `get_order_status`, `search_help`, `reschedule_delivery` (write), `create_refund` (needs approval). Definitions with clear descriptions, strict schemas and examples (lesson 2).
- Compact results the model can use: amounts in naira, dates with time zone, counts and a note when a list is cut.
- Error results written for the model: what went wrong and what to do next.

### Part B: the gate

- Validation of every call (E01) and the policy gate (E03): ownership from the signed-in session, risk levels, limits, a cap on writes per conversation, idempotency keys for refunds.
- Approval: the model can only **prepare** a refund. The CLI shows the agent exactly what will happen; the refund runs only with a token tied to those exact arguments.
- An audit log line for every decision.

### Part C: the loop

- The loop of E02 with a step limit, a token budget, repeated-call detection, parallel reads run concurrently, and one result per call id.
- Adapters for OpenAI's Responses API and Anthropic's Messages API (E04), with the tool loop written once. Use your Module 4.1 client for retries and logging of the model calls.

### Part D: tracing and evaluation

- One JSON line per step (model call or tool call) with conversation id, timings, tokens, decision and result size.
- An evaluation of at least 20 scripted or real requests, with the expected tool calls: right tool, right arguments, unnecessary calls, steps per task, disallowed actions attempted and refused. Include at least three manipulation attempts (the provided message and two of your own).
- `REPORT.md`: the evaluation table, three traces explained (one success, one tool failure, one manipulation attempt), and what you changed after reading them.

### Part E: tests

- Offline tests with the fake shop and scripted model: validation errors, another customer's order refused, a refund waiting for approval, an approval for a different amount rejected, a repeated refund returning the first result, a failing tool turned into an error result, the step limit, and the manipulation message never producing a refund.
- `pytest` passes with no network and no API key.

## Out of scope

A web interface, real payments, and agents that plan long tasks (Module 4.5). If you have no API key, run the evaluation with the scripted model and say so clearly.

## Hints

- Write the gate and its tests before connecting any model. The gate is the part that must be right.
- Take the customer id from the session object, never from the model's arguments, in every tool.
- Read your traces. Most fixes are in tool descriptions and error messages, not in the system prompt.
