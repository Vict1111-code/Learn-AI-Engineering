---
id: c05
title: The output is a stranger, and some actions wait for a human
minutes: 55
---

## Concept

When the model replies, it is tempting to trust it: it is your model, running your prompt. But everything from lessons 2 and 3 says otherwise. The user's message and the retrieved documents can steer the model, so its output can carry an attacker's intent. Therefore: **treat the model's output exactly as you treat any input from a stranger.** Do not let it become a command, a database query, a shell line, an HTML page or a tool call without the same checks you would apply to text typed by an unknown user. And for any action that spends money, sends a message, or deletes something, the model's say-so is never enough; a human approves it.

## Deep dive

Two habits make output safe.

**Validate and bound what the output can trigger.** The model often returns structured output, say JSON naming a tool and arguments. Before acting, parse it strictly, check the tool is on the allow-list (lesson 4), check the arguments against the schema, and check the user is allowed that action. If the output is text that will be shown in a page, escape it, or an injected `<script>` becomes stored cross-site scripting (Module cy05). Output handling is just input handling, pointed the other way.

**Put a human on the irreversible.** List your actions by cost. Reading data is cheap and reversible; the model can trigger those directly. Sending an email, issuing a refund, deleting a record, changing a setting: these are not. For those, the model may only *prepare* the action; a person reviews and commits it. This is the single most important control in the whole module, because it holds even when every other wall is breached: a fooled model, a poisoned document, a clever payload, all of them still stop at the human on the costly action.

This is **excessive agency** in the OWASP list: the failure of giving a model the standing power to act on its own beyond what is safe. The cure is not a smarter model; it is less standing power. Automate the triage and the drafts; keep the person on the decision that matters. The same lesson closed Module cy08 (a model is one layer); here it becomes a concrete rule about which tool calls auto-run and which wait.

## Technical example

Decide, from a policy, whether an action auto-runs or needs a human. Deterministic, no model.

```python
RISKY = {"send_email", "issue_refund", "delete_record", "change_setting"}

def decide(tool_name, allowed):
    if tool_name not in allowed:
        return "refuse"              # not even a real tool (lesson 4)
    return "needs_human" if tool_name in RISKY else "auto"

allowed = {"get_order", "search_docs", "issue_refund"}
for name in ["get_order", "issue_refund", "delete_everything"]:
    print(f"{name}: {decide(name, allowed)}")
```

It prints:

```text
get_order: auto
issue_refund: needs_human
delete_everything: refuse
```

A read runs on its own; a refund the model asks for is held for a person; a tool that does not exist is refused outright. The model proposes; your policy disposes. Exercises E06 and E07 build this decision and the check that the output names only tools you allow.

## Real-life scenario

An assistant can email customers. A retrieved document (poisoned) steers the model to return a tool call: email every customer a link. The output looks like a normal `send_email` request.

*What if `send_email` was on the "needs a human" list?* The call is prepared and shown to a support agent, who sees a mass email to the whole customer list, recognises it as wrong, and stops it. The model was fooled; the human on the costly action held the line.

*What if the app had instead trusted the output and sent it?* The attack succeeds completely, from a document nobody at the company wrote with bad intent, through a model doing exactly what its input steered it to. No system was "hacked"; the app simply trusted its own output.

## Common mistakes

- Trusting the model's output because it came from "our model".
- Letting output become a tool call, a query or page HTML without the same checks as user input.
- Giving the model standing power to send, pay or delete (excessive agency).
- Deciding risk in the prompt ("only refund if sure") instead of in code that holds the action.
- Assuming a better model removes the need for a human on irreversible actions.

## Check yourself

1. Why is the model's output treated as a stranger's input?
2. What two checks does structured output pass before it may trigger a tool?
3. Which actions must wait for a human, and why is that the strongest control?
4. What is "excessive agency", and what is its cure?
5. Why must the risk decision live in code, not in the prompt?

## Sources

Composed from the OWASP Top 10 for Large Language Model Applications (insecure output handling, excessive agency), Anthropic's "Building effective agents", and NIST AI 100-2.
