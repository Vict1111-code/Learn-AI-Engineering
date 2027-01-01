---
id: c04
title: "The tool loop in production: limits, errors, parallel calls and tracing"
minutes: 60
---

## In plain words

A delivery rider runs errands from a list: pick up here, drop off there, come back for the next one. A good dispatcher still sets rules: at most so many stops, back by six, call if a shop is closed, and write down every stop. Without those rules, one confused rider can drive in circles all day. The tool loop is the same: the model suggests the next errand, your code sets the limits, handles the closed shops and keeps the log. **Remember: your code owns the loop and always decides when it stops.**

## Concept

The loop from lesson 1 fits in ten lines of code. Running it for thousands of real users needs more: a hard limit on steps so a confused model cannot loop forever, budgets on time, tokens and money, a plan for every kind of failure, parallel calls run safely, and a trace of every step so you can see what the model did and why. This lesson turns the toy loop into something you would let customers use.

The guiding idea: **your code owns the loop.** The model suggests the next step; your loop decides whether to take it, and when to stop.

## Deep dive

**Stopping rules.** Stop when:

- the model returns a normal answer (the happy path);
- the step limit is reached (for example 6 tool rounds), then return a polite fallback ("I could not finish this; a colleague will follow up") and log it;
- the time budget runs out (say 20 seconds for a chat reply);
- the token or cost budget for this conversation runs out;
- the model repeats the **same call with the same arguments** two or three times: it is stuck; tell it so once, then stop;
- a policy check refuses an action that the task cannot do without (lesson 3).

**Kinds of failure, and what to send back.**

- *Invalid arguments*: return a clear error as the tool result (with `is_error` at Anthropic) so the model can correct itself. Count these; many of them mean a bad tool description.
- *Tool failed* (timeout, service down): retry with backoff inside your tool code for safe, idempotent reads (Module 4.1); otherwise return an error the model can explain to the user. Never retry a side-effect tool unless it is idempotent.
- *Not allowed*: return a refusal that says it is final ("This action is not permitted for this account"), so the model does not try other routes.
- *Model API error*: the Module 4.1 client handles retries for the model call itself.

**Parallel calls.** When the model asks for several independent reads, run them concurrently (with `asyncio.gather`, Module 0.3) to save time, and send all results back together, matching each result to its call id. Run side-effect calls one at a time, in order, each through the policy gate. If one parallel call fails, still send results for all the others plus an error for the failed one: every call id needs exactly one result, or many APIs reject the next request.

**Keeping the context small.** Every tool result stays in the conversation and is sent again on every later step. Large results make each step slower and more expensive. Return compact results (lesson 2); for long conversations, replace old tool results with short summaries once they are no longer needed (Module 4.7).

**Streaming.** For a chat interface, stream the model's text, and show a short status while tools run ("Checking your order..."). Users accept a few seconds of waiting when they can see that something is happening.

**Tracing.** Log one structured record per step, linked by a conversation id: the model call (prompt id, tokens, latency, stop reason), each tool call (name, validated arguments, decision, duration, result size, error), and the final answer. With traces you can answer questions such as "which tool fails most?", "how many steps does a typical request take?", "what did the model see right before it made that mistake?". Module 5.4 builds this into full observability.

**Evaluating tool use.** Build a set of requests with the expected tool calls and arguments, and measure: right tool chosen, arguments correct, unnecessary calls, steps per task, task success, and refusals of disallowed actions. Run it after every change to tools, descriptions, prompts or model, like the RAG report of Module 4.3. Module 5.3 goes further into agent evaluations.

## Technical example

A loop with a step limit, an error result for a failing tool, and detection of a repeated call. The "model" is a script of replies, as in the project's fake model:

```python
import json

def get_balance(account):
    if account == "broken":
        raise TimeoutError("bank service did not answer in 3 s")
    return {"account": account, "balance_naira": 48_250}

TOOLS = {"get_balance": get_balance}

def run(model_replies, max_steps=4):
    seen, history = set(), []
    for step, reply in enumerate(model_replies[:max_steps], start=1):
        if reply["type"] == "answer":
            return f"answer after {step - 1} tool rounds: {reply['text']}", history
        key = (reply["name"], json.dumps(reply["args"], sort_keys=True))
        if key in seen:
            return "stopped: the same call was repeated", history
        seen.add(key)
        try:
            result = {"ok": TOOLS[reply["name"]](**reply["args"])}
        except Exception as e:
            result = {"is_error": True, "message": f"{type(e).__name__}: {e}"}
        history.append((reply["name"], result))
    return "stopped: step limit reached", history

ok = [{"type": "tool", "name": "get_balance", "args": {"account": "0123"}},
      {"type": "answer", "text": "Your balance is 48,250 naira."}]
stuck = [{"type": "tool", "name": "get_balance", "args": {"account": "broken"}}] * 3
for script in (ok, stuck):
    outcome, history = run(script)
    print(outcome)
    for name, result in history:
        print("  ", name, result)
```

It prints:

```text
answer after 1 tool rounds: Your balance is 48,250 naira.
   get_balance {'ok': {'account': '0123', 'balance_naira': 48250}}
stopped: the same call was repeated
   get_balance {'is_error': True, 'message': 'TimeoutError: bank service did not answer in 3 s'}
```

The failing call returned an error the model could explain; when the model just asked again with the same arguments, the loop stopped instead of hammering a service that was down. Exercise 2 builds the full loop with parallel calls and budgets.

## Real-life scenario

A travel startup in Kigali launches a booking assistant with no step limit. One night the flight-search API starts returning errors. The model keeps retrying with tiny variations of the same search, 60 to 80 times per conversation, and a week of the team's model budget is spent in six hours, on conversations that all ended in "sorry, something went wrong".

What if the loop had a step limit of 6, stopped on repeated calls, and returned "the flight search is not available right now, please try again later" after the first service error? Each failed conversation would have cost a few cents instead of a few dollars, and users would have got a clear message in seconds instead of a long silence.

## Common mistakes

- No step, time or cost limit on the loop.
- Raising an exception out of the loop when a tool fails, instead of returning an error result the model can use.
- Forgetting to send a result for every call id after parallel calls, so the next request is rejected.
- Retrying side-effect tools that are not idempotent.
- Letting huge tool results pile up in the conversation.
- No traces, so nobody can tell why the model looped or chose the wrong tool.

## Check yourself

1. List five reasons for the loop to stop.
2. What should a tool result say when the service is down? When the action is not allowed?
3. What if one of three parallel calls fails? What do you send back?
4. Name three numbers you would track to evaluate tool use.
