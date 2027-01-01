---
id: c01
title: "How tool calling works: the model asks, your code acts"
minutes: 60
---

## In plain words

Think of a customer at a bank counter and a clerk behind the glass. The customer cannot walk into the vault; they fill in a slip that says what they want, and the clerk checks it, does the work, and passes back the result. A model with tools is the customer: it can only write the slip ("look up order ORD-554433"). Your code is the clerk, who decides whether to do it and hands back the answer. **Remember: the model only asks; your code checks and acts.**

## Concept

A language model can only produce text. It cannot check a bank balance, look up an order, or book a delivery. **Tool calling** (also called function calling) is how it gets those abilities without ever running anything itself. You describe a few functions to the model: their names, what they do, and what arguments they take. When the model decides that one would help, it does not answer in prose; it replies with a structured request, "call `get_order_status` with `{"order_id": "ORD-554433"}`". **Your code** checks the request, runs the real function, and sends the result back. The model then reads the result and writes its answer, or asks for another tool.

The key idea to hold on to: **the model never executes anything.** It proposes; your code decides and acts. That is what makes tools safe enough to build products on, as long as your code takes its job seriously (lesson 3).

## Deep dive

**The loop.**

1. You send the conversation **and** the list of tool definitions.
2. The model replies either with a normal answer (done) or with one or more **tool calls**: a tool name, an id, and arguments as JSON.
3. Your code validates the arguments, runs each tool, and sends back a **tool result** for each call, tagged with the same id.
4. Go to step 2 with the longer conversation. Stop when the model gives a normal answer, or when you hit your own limit on steps (lesson 4).

Because the API is stateless (Module 4.1), every round trip sends the whole conversation again, including the tool calls and results. Tool use multiplies tokens, latency and cost; count them.

**A tool definition** has three parts:

- a **name** (`get_order_status`), short and specific;
- a **description** in plain words: what it does, when to use it, and when not to; the model reads it like documentation;
- a **parameters schema** in JSON Schema: argument names, types, which are required, allowed values (`enum`), formats.

**Two providers, same idea.** OpenAI's Responses API takes `tools=[{"type": "function", "name": ..., "description": ..., "parameters": {...}}]` and returns output items of type `function_call` with `call_id`, `name` and `arguments` (a JSON *string* you must parse); you answer with items of type `function_call_output` carrying the same `call_id`. Anthropic's Messages API takes `tools=[{"name": ..., "description": ..., "input_schema": {...}}]`; a reply with `stop_reason` `"tool_use"` contains `tool_use` content blocks with `id`, `name` and `input` (already a parsed object); you answer with a user message holding `tool_result` blocks with the matching `tool_use_id`, and `is_error: true` when the tool failed. Exercise 4 translates between the two.

**Controlling the choice.** By default the model decides whether to call a tool ("auto"). You can force it to call some tool ("required" at OpenAI, `{"type": "any"}` at Anthropic), force one specific tool, or forbid tools ("none"). Forcing one tool is a neat way to get structured output when the provider's own structured outputs do not fit.

**Several calls at once.** A model may ask for several tools in one turn ("look up both orders"). These **parallel calls** can run at the same time in your code; send all their results back together, each with its own id. If the calls depend on each other, or if one has side effects, you may prefer to run them one by one; some APIs let you switch parallel calls off.

**Strict schemas.** Both providers can constrain tool arguments to your schema (OpenAI's `strict: true`, Anthropic's strict tool use). It removes most malformed calls. As with structured outputs, you still validate: a schema can say "a string that looks like ORD-123456"; only your code knows whether that order belongs to this customer.

## Technical example

One full round trip, written by hand with a pretend model, in the shape of Anthropic's Messages API:

```python
import json

def get_order_status(order_id):
    orders = {"ORD-554433": "out for delivery", "ORD-120934": "delivered"}
    return {"order_id": order_id, "status": orders.get(order_id, "unknown")}

TOOLS = {"get_order_status": get_order_status}

# 1. The model's reply asks for a tool instead of answering.
reply = {"stop_reason": "tool_use", "content": [
    {"type": "text", "text": "Let me check that order."},
    {"type": "tool_use", "id": "toolu_01", "name": "get_order_status", "input": {"order_id": "ORD-554433"}},
]}

# 2. Our code runs each requested tool and builds the tool results.
results = []
for block in reply["content"]:
    if block["type"] == "tool_use":
        output = TOOLS[block["name"]](**block["input"])
        results.append({"type": "tool_result", "tool_use_id": block["id"], "content": json.dumps(output)})

# 3. The results go back as the next user message, with the matching id.
next_message = {"role": "user", "content": results}
print(json.dumps(next_message, indent=1))
```

It prints:

```text
{
 "role": "user",
 "content": [
  {
   "type": "tool_result",
   "tool_use_id": "toolu_01",
   "content": "{\"order_id\": \"ORD-554433\", \"status\": \"out for delivery\"}"
  }
 ]
}
```

The model would then reply with text such as "Your order ORD-554433 is out for delivery." With a real API you also send the assistant's tool-use message back in the history, before the results.

## Real-life scenario

A pharmacy chain in Lagos adds a chatbot that answers "is Augmentin in stock at the Lekki branch?". The first version pastes the whole stock list into every prompt: 40,000 tokens per question, slow and expensive, and out of date within the hour. The second version gives the model one tool, `check_stock(product, branch)`, which queries the live database. Each question now costs a few hundred tokens and gets today's number.

What if the team had also given it `update_stock(product, branch, quantity)` "for convenience"? A confused or manipulated model could change real stock numbers. A read-only assistant should get read-only tools. Lesson 3 is about exactly this.

## Common mistakes

- Thinking the model runs the function. It only asks; your code is responsible for what happens.
- Forgetting to send the assistant's tool-call message back before the tool results, or mismatching the ids.
- Treating `arguments` as trusted input. Parse it, validate it, check permissions.
- Writing a one-word description, so the model guesses when to use the tool.
- Not counting the extra round trips in your cost and latency estimates.

## Check yourself

1. Describe the tool loop in four steps.
2. What are the three parts of a tool definition, and which one does the model read like documentation?
3. What if the model asks for two tools in one turn? How do you send the results back?
4. Why validate arguments even with strict schemas switched on?
