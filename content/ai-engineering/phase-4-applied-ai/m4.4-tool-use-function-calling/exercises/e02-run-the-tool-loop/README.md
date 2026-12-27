# E02. Run the tool loop, with limits and honest errors

**Scenario.** Your support assistant answers questions about orders by calling tools. In production, models sometimes ask for several tools at once, call a tool that fails, loop on the same call, or never finish. You write the loop that runs the conversation safely: it executes calls, sends back exactly one result per call, and always stops.

Only the Python standard library is needed. The model is a function you are given.

**Task.** Messages use a provider-neutral form:

- the user: `{"role": "user", "content": text}`
- the model's turn, as returned by `model(messages)`: `{"role": "assistant", "text": str, "calls": [{"id", "name", "args"}], "tokens": int}` (`calls` is empty when the model is done)
- a tool result you add: `{"role": "tool", "call_id": id, "content": json_text, "is_error": bool}`

Write `run_conversation(model, tools, user_text, max_steps=5, max_tokens=10_000)` that returns a dict `{"status", "answer", "messages", "steps", "tokens"}`:

- Start with the user message. Each step: call `model(messages)`, append its turn to `messages`, add its `tokens` to the total, and count one step.
- If it has no calls: status `"done"`, answer = its text.
- Otherwise, for each call in order, append one tool result:
  - unknown tool: `is_error` true, content `{"error": "unknown tool NAME"}`;
  - the tool raises: `is_error` true, content `{"error": "<ExceptionName>: <message>"}`;
  - otherwise `is_error` false, content = `json.dumps(result)`.
  - Use `json.dumps(..., sort_keys=True)` for all content.
- **Repeated call**: if a call has the same name and the same args (compare `json.dumps(args, sort_keys=True)`) as any earlier call in this conversation, do not run it; its result is an error `{"error": "repeated call: you already have this result"}`. If **every** call in a turn is repeated, stop with status `"stuck"`, after adding those results.
- After a turn with calls, stop with status `"step_limit"` if `steps == max_steps`, or `"token_limit"` if the total tokens have reached `max_tokens`.
- When stopping for any reason other than `"done"`, the answer is `FALLBACK`.

**What if** a tool raised an exception and your loop let it crash? The customer sees a server error. Returned as an error result, the failure becomes something the model can explain: "the tracking service is not responding, please try again in a few minutes".
