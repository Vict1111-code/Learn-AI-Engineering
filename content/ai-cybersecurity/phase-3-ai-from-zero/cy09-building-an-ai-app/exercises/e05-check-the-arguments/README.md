# E05. Check the arguments

**Scenario.** An allowed tool can still be called with bad input (lesson 4). Each tool declares what it needs, and you validate the model's arguments against that schema before running.

**Task.** Write `validate(args, schema)`.

- `schema` maps a field name to a dict `{"type": t, "required": bool}`, where `t` is `int`, `str`, `float` or `bool`.
- Return a list of human-readable problems (empty list means valid):
  - a required field that is missing: `"<field> is required"`
  - a field present with the wrong type: `"<field> must be <type name>"`
  - a field not in the schema at all: `"<field> is not allowed"`
- Check fields in the schema's order first, then any extra fields in the args' order.

**Hints.** Loop `schema.items()` for missing/typed checks (`isinstance(args[f], t)`). Watch one Python gotcha: `bool` is a subclass of `int`, so for an `int` field reject a `bool` explicitly. Then loop `args` for keys not in `schema`.

**What if** you skipped the "not allowed" check? A model could pass an extra field your tool quietly accepts, smuggling data into a call you thought you understood. Reject what you did not ask for.

**This is a piece of the project.** Validation sits right after the allow-list, before any tool runs.
