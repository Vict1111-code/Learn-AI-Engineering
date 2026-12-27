# E07. Only the tools we allow

**Scenario.** The model's output is untrusted (lesson 5). When it returns a tool request as JSON, you parse it strictly and accept it only if it names a permitted tool with a dict of arguments. Anything else is refused, not guessed.

**Task.** Write `parse_action(output, allowed)`.

- `output` is a JSON **string** the model returned.
- Return `{"action": "call", "tool": name, "args": args}` only if: the JSON parses, it is an object with a string `"tool"` that is in `allowed`, and `"args"` is an object (dict). Missing `"args"` means `{}`.
- In every other case (invalid JSON, not an object, missing or non-string tool, tool not allowed, `args` not an object) return `{"action": "refuse"}`.

**Hints.** `import json` and wrap `json.loads` in `try/except (ValueError)`. Then check types with `isinstance`, check the tool is in `allowed`, and default `args` to `{}` only when the key is absent (a present-but-wrong `args` is a refusal).

**What if** you accepted any tool name the output contained, trusting the model to name only real ones? A steered model could ask for a tool you never exposed. The output is a stranger; check it against the allow-list, not against your hopes.

**This is a piece of the project.** This is the gate between the model's words and your dispatcher.
