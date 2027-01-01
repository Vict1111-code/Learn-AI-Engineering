---
id: c02
title: "Designing tools a model can use well"
minutes: 60
---

## In plain words

Imagine leaving a new house-help a list of jobs written on a card, and then going out of reach for the day. If the card says "do the stuff in the kitchen", you will come home to surprises. If it says "wash the plates in the sink, not the glasses in the cupboard", you get what you wanted. A tool definition is that card: the model cannot call you to ask what you meant, so the name, the description and the arguments must say it all, briefly. **Remember: write every tool as if for a smart newcomer who cannot ask a single question.**

## Concept

A model chooses and fills in tools the way a new colleague uses an unfamiliar internal API: by reading the names and the documentation, and guessing the rest. Clear tools get used correctly; vague ones get misused, called with invented arguments, or ignored. Designing tools for a model is ordinary API design with one twist: **your reader is a model that cannot ask you questions**, and every word of the definition costs tokens on every request.

A useful test: if you gave the tool list to a smart new hire with no other context, could they pick the right tool and fill in the arguments correctly for ten typical requests? If not, neither can the model.

## Deep dive

**Few, focused tools.** Every tool you add makes the choice harder and the prompt longer. Ten clear tools beat forty overlapping ones. Prefer tools that match **tasks** ("find_customer_orders") over tools that mirror your database ("query_table"). If two tools are often called one after the other, consider one tool that does both.

**Names.** Verb and object, specific, consistent: `get_order_status`, `list_branches`, `create_refund_request`. Avoid names that differ by one word with very different effects (`update_order` and `upsert_order`).

**Descriptions that teach.** Say what the tool does, when to use it, when **not** to use it, and what it returns. Give an example of a good input. Mention limits ("returns at most 20 orders, newest first"). Most bad tool calls trace back to a description that left something out.

**Parameters.**

- Use JSON Schema types precisely: `integer` not `number` for counts, `enum` for fixed choices, `pattern` or `format` for ids and dates.
- Mark required arguments as required; give optional ones sensible defaults in your code.
- Prefer ids the model has seen in the conversation or in an earlier tool result over free text it must invent. A tool that takes `customer_name` invites guessing; one that takes `customer_id`, found by `find_customer`, does not.
- Keep nesting shallow. Deeply nested objects fail more often.
- Describe units and formats: "amount in kobo (integer)", "date as YYYY-MM-DD in Lagos time".

**Results the model can use.** The result is read by the model, so return what it needs to answer, in a compact form: the fields that matter, with names that explain themselves. A 5,000-line JSON dump wastes tokens and buries the answer. Paginate or truncate large results and **say so** in the result ("showing 20 of 312; ask with page=2"). Return ids that later tools need.

**Errors the model can act on.** When a call fails, the error message is a prompt. "Error 400" teaches nothing. "No order with id ORD-55443 found. Order ids look like ORD- followed by 6 digits; ask the customer to check the number" lets the model recover on its own. Distinguish errors the model can fix (bad argument) from those it cannot (service down: tell the user to try later) and those it must not try to work around (not allowed).

**Side effects and idempotency.** Tools that change the world (create, update, send, pay) need extra design:

- Make them **idempotent** where you can: accept a request id, so the same call repeated (a retry, or a model that asks twice) does not create two refunds.
- Split "prepare" from "commit": `draft_refund` returns a summary that a person approves; `submit_refund` acts only with an approval token (lesson 3).
- Return a clear record of what happened, so the model does not repeat the action because it is unsure.

**Test tool definitions like prompts.** Write a small set of requests with the tool call you expect for each, run them against your model, and count wrong tool choices and wrong arguments. Change one description at a time and run again. This is the regression testing of Module 4.1 applied to tools.

## Technical example

A vague definition and a better one for the same function:

```python
import json

vague = {"name": "order", "description": "Order stuff.",
         "parameters": {"type": "object", "properties": {"q": {"type": "string"}}}}

better = {
    "name": "get_order_status",
    "description": ("Look up the delivery status of one order. Use it when the customer asks where an order is or "
                    "whether it was delivered. Do not use it to change an order. Returns the status, the last update "
                    "time and the rider's estimated arrival when out for delivery."),
    "parameters": {
        "type": "object",
        "properties": {"order_id": {"type": "string", "pattern": "^ORD-[0-9]{6}$",
                                    "description": "The order id, for example ORD-554433, as given by the customer."}},
        "required": ["order_id"],
        "additionalProperties": False,
    },
}
for tool in (vague, better):
    print(tool["name"], len(json.dumps(tool)), "characters,", len(tool["parameters"].get("required", [])), "required")
```

It prints:

```text
order 123 characters, 0 required
get_order_status 547 characters, 1 required
```

The better definition costs a few hundred more characters on each request and saves far more in wrong calls, retries and confused answers. Most providers count tool definitions as input tokens, and prompt caching (Module 4.1) makes a stable tool list cheap.

An error message written for the model, not for a log file:

```python
def get_order_status(order_id):
    known = {"ORD-554433": "out for delivery"}
    if order_id not in known:
        return {"error": "not_found",
                "message": f"No order {order_id}. Order ids look like ORD-123456. Ask the customer to check the number."}
    return {"order_id": order_id, "status": known[order_id]}

print(get_order_status("ORD-55443"))
```

It prints:

```text
{'error': 'not_found', 'message': 'No order ORD-55443. Order ids look like ORD-123456. Ask the customer to check the number.'}
```

## Real-life scenario

A logistics company in Abuja gives its support assistant one tool, `run_query(sql)`, "because it is flexible". The model writes SQL against a schema it barely knows: wrong table names, slow full-table scans, and once a query that returned 80,000 rows into the prompt, which cost more than the whole day's other traffic. The team replaces it with four task tools (`find_customer`, `list_orders`, `get_order_status`, `get_rider_location`), each with a clear description and a row limit. Wrong calls drop sharply and every answer is cheaper.

What if they had kept the SQL tool and only "improved the prompt"? The model would still be guessing table names, and one bad query could still lock the database at peak hours. A narrow, well-described tool is a design fix; a longer prompt is a hope.

## Common mistakes

- One giant flexible tool instead of a few task-shaped ones.
- Descriptions that say what the tool is, but not when to use it or what it returns.
- Free-text arguments where an id from an earlier result would remove the guesswork.
- Returning huge raw results instead of the fields the model needs, without saying when results were cut.
- Error messages that do not tell the model what to do next.
- Side-effect tools that are not idempotent, so a repeated call doubles the action.

## Check yourself

1. Why are task-shaped tools better than a single "run any query" tool?
2. Name four things a good tool description says.
3. What if a tool returns 300 results? What should the result contain?
4. How does a request id make a "create refund" tool safer?
