---
id: c04
title: "Structured output: schemas, Pydantic and repair"
minutes: 60
---

## In plain words

Imagine a market trader who sends you a written order every morning, and a clerk who types it into the stock book. If the trader writes "a few bags, maybe blue", the clerk is stuck. So you give the trader a form with boxes: item, number, colour from a fixed list. Even with a form, someone can write 50 in a box meant for 1 to 5, so the clerk still checks every box before typing it in. When a box is wrong, the clerk sends the form back with a note saying exactly which box to fix. **Remember: ask for a fixed shape, check every answer against it, and send back clear notes when it is wrong.**

## Concept

Most model output in a product is not read by a person. It is read by code: a router, a database, another service. Code needs structure: the right fields, the right types, allowed values only. You describe the structure once, as a Pydantic model (which produces a JSON schema), and you make sure every answer fits it before your code uses it. Providers can now constrain answers to a schema. You still validate, because the schema cannot express every rule, and answers can still be refused or cut off.

## Deep dive

**Three levels of help.**

1. **Ask in the prompt**: "Reply with JSON with fields ...". Works often, fails sometimes: extra text, a Markdown fence, a field missing, a value invented.
2. **JSON mode**: the API guarantees valid JSON, but not your fields.
3. **Structured outputs**: the API constrains generation to your schema. OpenAI's Python SDK offers `client.responses.parse(..., text_format=Ticket)` and returns `output_parsed`. Anthropic's offers `client.messages.parse(..., output_format=Ticket)` and returns `parsed_output`; the schema travels in `output_config.format`.

**What a schema guarantees, and what it does not.** Both providers say that your application still needs to handle refusals, incomplete answers and API errors, and to check business rules that the schema cannot express. Anthropic's documentation adds that its API does not enforce some constraints, such as string lengths, so your code must check them. A schema can say that `urgency` is an integer; only your code knows that an urgent ticket must have an order number. So the order is: check the stop reason, parse, validate with Pydantic, then check your own rules.

**Pydantic.** A `BaseModel` with type hints is your schema. `Field(ge=1, le=5)` bounds a number, `Literal[...]` fixes allowed values, `pattern=` checks a string format. `model_json_schema()` produces the JSON schema to send, and `model_validate_json()` checks an answer and gives a clear error per field.

**Repair loops.** When an answer fails validation (or when your provider or model has no structured outputs), send the error back: add the bad answer as an assistant message and a short user message that names the field and the problem. Models usually fix a named mistake in one try. Limit the repairs (one or two), count them, and log the failures: they show you where the prompt or the schema is unclear. E03 measures this on 50 inputs.

**Designing schemas.** Small, flat schemas fail less. Give each field a clear name and a description. Use `Literal` lists instead of free text where you can. Include an "other" or "unknown" value, so the model is not forced to invent a category. Keep an optional field optional, and say what `null` means.

## Technical example

The ticket schema, its fields, a valid answer and an invalid one:

```python
from typing import Literal, Optional

from pydantic import BaseModel, Field, ValidationError


class Ticket(BaseModel):
    category: Literal["billing", "delivery", "account", "other"]
    urgency: int = Field(ge=1, le=5)
    order_id: Optional[str] = Field(default=None, pattern=r"^ORD-\d{6}$")


print(sorted(Ticket.model_json_schema()["properties"]))
print(Ticket.model_validate_json('{"category": "billing", "urgency": 4, "order_id": "ORD-554433"}'))
try:
    Ticket.model_validate_json('{"category": "refunds", "urgency": 9}')
except ValidationError as e:
    for err in e.errors():
        print(err["loc"][0], "->", err["msg"])
```

It prints:

```text
['category', 'order_id', 'urgency']
category='billing' urgency=4 order_id='ORD-554433'
category -> Input should be 'billing', 'delivery', 'account' or 'other'
urgency -> Input should be less than or equal to 5
```

With an API's structured outputs:

```python
# Needs the internet and OPENAI_API_KEY.
import os
from openai import OpenAI

response = OpenAI().responses.parse(model=os.environ["MODEL"], text_format=Ticket,
                                    input=[{"role": "system", "content": "Turn the message into a ticket."},
                                           {"role": "user", "content": "I was charged twice for ORD-554433!"}])
print(response.status, response.output_parsed)
```

```python
# Needs the internet and ANTHROPIC_API_KEY.
import os
import anthropic

response = anthropic.Anthropic().messages.parse(
    model=os.environ["MODEL"], max_tokens=300, output_format=Ticket,
    system="Turn the message into a ticket.",
    messages=[{"role": "user", "content": "I was charged twice for ORD-554433!"}])
print(response.stop_reason, response.parsed_output)
```

## Real-life scenario

A delivery company extracts addresses from WhatsApp messages. The schema has `street`, `area` and `city`, all required. For messages like "same place as last time", the model invents an address, because the schema forces it to fill every field. What if the schema had allowed `null` and a field `needs_clarification`? The model can then say "I do not know", and the app asks the customer instead of sending a rider to a made-up street. Making a field optional made the system more correct, not less.

## Common mistakes

- Parsing the answer with `json.loads` and using it without validation.
- Trusting structured outputs for rules the schema cannot express.
- Ignoring refusals and cut-off answers before parsing.
- Retrying a failed answer without telling the model what was wrong.
- Required fields with no way to say "unknown", which forces invented values.

## Check yourself

1. What does `Field(ge=1, le=5)` do, and where does the check happen?
2. Why do you still validate when the API enforces a schema?
3. What if the model invents a category? How does a repair message fix it?
4. When should a field be optional, and how do you tell the model what `null` means?
