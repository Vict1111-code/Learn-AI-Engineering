# E03. Validate model output, and repair it

**Scenario.** A support inbox gets hundreds of messages a day. A model turns each one into a ticket: a category, an urgency from 1 to 5, a short summary and the order number if there is one. Your code then routes the ticket. If one malformed reply crashes the router, nobody gets help. You define the ticket with Pydantic, parse what the model sends, and when it is wrong, tell the model exactly what to fix.

You need Pydantic, which the browser loads by itself. The tests give you a fake model that makes the mistakes real models make: JSON inside a Markdown fence, a friendly sentence before the JSON, a category that does not exist, an urgency of 7, a missing field.

**Task.**

- `Ticket`: a Pydantic model with `category` (one of `"billing"`, `"delivery"`, `"account"`, `"other"`), `urgency` (an integer from 1 to 5), `summary` (a string of 1 to 120 characters) and `order_id` (`None`, or `"ORD-"` followed by exactly six digits).
- `extract_json(text)`: return the JSON object inside the text. Remove a Markdown fence (```` ```json ```` … ```` ``` ````) if there is one, and otherwise take the text from the first `{` to the last `}`. Raise `ValueError` if there is no `{`.
- `parse_ticket(text)`: `extract_json`, then validate into a `Ticket`. Let Pydantic's `ValidationError` (or the `ValueError`) pass through.
- `repair_message(error)`: a short message for the model, starting with `Your last reply was not valid.`, then one line per problem. For a `ValidationError`, each line is `- <field>: <Pydantic's message>`. For a `ValueError`, one line `- no JSON object found`. End with `Reply with only the corrected JSON object.`
- `get_ticket(model, message, max_repairs=2)`: send `[{"role": "system", "content": SYSTEM}, {"role": "user", "content": message}]` to `model(messages)`, which returns text. If parsing fails, add the model's reply as an `assistant` message and your repair message as a `user` message, and ask again, at most `max_repairs` times. Return `(ticket or None, number of calls)`.
- `run_batch(model, messages, max_repairs=2)`: returns `{"first_try": n, "after_repair": n, "failed": n, "calls": n}` over all messages.

**What if** you just retried with the same messages instead of sending the error back? The model has no idea what was wrong, and many mistakes repeat. Sending the exact field and problem back fixes most of them in one more call. Count those extra calls: they cost money, and the batch report shows how many.
