# E04. A tool behind an allow-list

**Scenario.** The model may *ask* to run a tool; your code decides whether to (lesson 4). The gate starts with an allow-list: a tool not on it never runs, closed by default.

**Task.** Write `dispatch(name, args, allowed)`.

- `allowed` maps a tool name to a function.
- If `name` is not in `allowed`, return `{"ok": False, "error": "tool not allowed"}` and run nothing.
- Otherwise call the function as `allowed[name](**args)` and return `{"ok": True, "result": <return value>}`.

**Hints.** Check membership first and return early. Call with `**args` to pass the dict as keyword arguments. Do not catch and hide errors from a genuinely allowed call in this exercise; just run it.

**What if** you ran `allowed.get(name, default)` with some default tool? A model that asked for a tool you never meant to expose would silently run something. Unknown must mean refuse, not substitute.

**This is a piece of the project.** Every tool the model asks for passes through this gate.
