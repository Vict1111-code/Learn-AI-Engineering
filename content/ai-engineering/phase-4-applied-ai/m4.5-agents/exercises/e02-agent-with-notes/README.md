# E02. An agent that keeps notes and knows when it is done

**Scenario.** A support manager asks: "Why did complaints go up this week?" Your agent can call tools to search tickets, count causes and check deliveries. Long tool results would fill its context, so after each step it keeps a short **notes** field, and old raw results are dropped from what the model sees. It also has a definition of done checked in code: the final answer must name a cause and a number, or the agent is told it is not finished.

Only the Python standard library is needed.

**Task.** The model is a function `model(view)` that receives a dict `{"goal", "notes", "last_result"}` and returns one of:

- `{"action": "tool", "tool": name, "args": dict, "notes": str}`: call a tool; `notes` replaces the old notes;
- `{"action": "finish", "answer": str, "notes": str}`.

Write `run_agent(goal, model, tools, done, max_steps=8, max_result_chars=200)` returning `{"status", "answer", "steps", "notes", "trace"}`:

- Start with `notes = ""` and `last_result = None`. Each call to `model` is one step.
- **Tool action**: unknown tool or an exception becomes `last_result = {"error": "..."}` (use the same texts as Module 4.4's E02: `"unknown tool NAME"` or `"<ExceptionName>: <message>"`); otherwise `last_result` is the tool's result. The model only ever sees the **last** result (older ones are gone), cut to `max_result_chars` characters of its `json.dumps(..., sort_keys=True)` text, with `"...[cut]"` appended when it was cut. Update `notes` from the model's reply.
- **Finish action**: if `done(answer)` is true, status `"done"`. Otherwise do not finish: set `last_result = {"error": "not done: " + reason}` where `reason` comes from calling `done(answer)` again in the form `done(answer, explain=True)` (it returns a string), and continue.
- After `max_steps` steps without finishing, status `"step_limit"` and answer `None`.
- `trace` is a list with one entry per step: `(action, tool name or None)`.

**What if** the agent kept every raw result? After ten tool calls with 2,000-character results, each step would resend 20,000 characters, most of them useless. The notes carry forward what matters.
