---
id: c04
title: Giving the model hands, tools behind an allow-list
minutes: 55
---

## Concept

A tool is a function you let the model ask you to run: look up an order, search the docs, send an email. Tools are what turn a chatbot into something useful, and they are also where a chatbot becomes dangerous, because a tool *does* something in the real world. The rule is simple and strict: **the model never runs a tool; it asks, and your code decides.** Your code checks the request against an allow-list of permitted tools, validates the arguments against a schema, and only then runs it. Everything the model "does" passes through that gate, and the gate is written by you.

## Deep dive

Picture the model's request as data: a name and some arguments, usually as JSON. Your dispatcher does four things, in order, and refuses at the first failure.

- **Is this tool on the allow-list?** If the name is not one you explicitly permit, refuse. Closed by default, the rule from access control in Module cy05. A model that hallucinates a tool name, or is steered to ask for one, gets nothing.
- **Are the arguments valid?** Each tool declares what it needs: which fields, of what type, required or not. Reject anything missing, mistyped or extra. This is the same "validate at the boundary" habit as a web form.
- **Is this allowed for this user, now?** A tool the model may call is not the same as a tool *this* user may trigger. Apply the user's permissions here, not in the model.
- **Run it, and capture the result** to feed back into the loop, recording what was run (lesson 6).

Underneath is **least privilege**, once more: give the model the fewest tools, each with the narrowest power, that the job needs. A support assistant that only ever needs to read orders should not hold a tool that refunds them. If a tool must exist for a risky action, split it: a `draft_refund` the model may call freely, and an `issue_refund` that only a human can trigger (lesson 5). The model's reach is exactly the set of tools you grant and no more, so grant little.

A tool's **description** matters too, because the model reads it to decide when to use the tool, but the description is not a security control. Never rely on "the tool's docs say admins only"; enforce it in the dispatcher, where text cannot argue its way past code.

## Technical example

A dispatcher with an allow-list. Unknown tools are refused; known ones run. Deterministic, no model.

```python
def make_dispatcher(allowed):
    def dispatch(name, args):
        if name not in allowed:
            return {"ok": False, "error": f"tool '{name}' is not allowed"}
        return {"ok": True, "result": allowed[name](**args)}
    return dispatch

TOOLS = {
    "get_order": lambda order_id: f"order {order_id}: ships Friday",
    "search_docs": lambda query: f"3 results for {query!r}",
}
dispatch = make_dispatcher(TOOLS)

print(dispatch("get_order", {"order_id": "A12"}))
print(dispatch("delete_everything", {}))        # not on the allow-list
```

It prints:

```text
{'ok': True, 'result': 'order A12: ships Friday'}
{'ok': False, 'error': "tool 'delete_everything' is not allowed"}
```

The model could ask for `delete_everything` all day; the dispatcher never runs what is not on the list. Exercise E04 builds this gate, and E05 adds argument validation so even an allowed tool refuses a malformed call.

## Real-life scenario

A team wires their model to a general `run_sql` tool so it can "answer any data question". It is flexible and a disaster waiting: a steered model can ask for any query, including ones that read or change data it should never touch. The tool's power is the whole database.

*What if they had given narrow tools instead, `get_order_status(order_id)` and `list_my_orders(user_id)`, each doing one safe thing?* A steered model could call those and still reach nothing it should not, because the tools themselves cannot express a dangerous request. Narrow tools are a wall that needs no cleverness.

*What if a risky tool genuinely had to exist?* Split it so the model can only draft the action and a human triggers it, and enforce the user's permissions in the dispatcher, never in the tool's description.

## Common mistakes

- Letting the model's requested tool name run without an allow-list check.
- One broad, powerful tool (`run_sql`, `shell`) instead of several narrow ones.
- Validating arguments loosely, so an allowed tool runs on bad input.
- Enforcing "who may use this" in the tool's description instead of in code.
- Granting tools the job does not need, because they might be handy.

## Check yourself

1. Who runs a tool, the model or your code, and why does the distinction matter?
2. List the four checks a dispatcher makes before running a tool.
3. Why is a broad `run_sql` tool more dangerous than several narrow tools?
4. Where must a user's permission be enforced, and where must it not?
5. Why is a tool's description not a security control?

## Sources

Composed from Anthropic's "Building effective agents", the OWASP Top 10 for Large Language Model Applications (excessive agency, insecure plugin design), and the Python json documentation.
