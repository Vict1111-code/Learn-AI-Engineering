# E05. Check tool arguments against the input schema

**Scenario.** Your help-centre MCP server has a `create_ticket` tool. Its input schema says what the model must send: a `subject` of 5 to 120 characters, a `priority` of `"low"`, `"normal"` or `"urgent"`, an optional `order_id` like `A-1234`, and nothing else. Lesson 3 says servers **must** validate inputs, because the model will send wrong types, missing fields and made-up values. You write the check that runs before every tool, and the wrapper that turns its verdict into a `tools/call` result the model can read and fix.

Only the Python standard library is needed.

**Task.** In `solution.py`:

- `check_arguments(schema, args)`: `schema` is an object schema with `properties`, optional `required` (a list) and optional `additionalProperties` (when it is `False`, no other keys are allowed). Return a list of error strings, empty when the arguments are fine, in this order:
  1. If `args` is not a dict: return `["arguments must be an object"]` and nothing else.
  2. For each name in `required`, in order, that is missing: `"missing required argument: NAME"`.
  3. Then for each key of `args` in **sorted** order:
     - not in `properties` and `additionalProperties` is `False`: `"unexpected argument: KEY"` (a key that is not in `properties` is otherwise not checked);
     - wrong `type`: `"KEY: expected TYPE"`, and no more checks for this key. Types: `"string"` (str), `"integer"` (int, not bool), `"number"` (int or float, not bool), `"boolean"` (bool), `"array"` (list), `"object"` (dict);
     - `enum`: `"KEY: must be one of A, B, C"` (the enum values joined by `", "`);
     - for strings, `minLength` and `maxLength`: `"KEY: at least N characters"`, `"KEY: at most N characters"`; `pattern` (use `re.search`, as JSON Schema does): `"KEY: does not match PATTERN"`;
     - for numbers, `minimum` and `maximum`: `"KEY: must be at least N"`, `"KEY: must be at most N"`.
     A key can collect several of these, in the order listed.
- `call_tool(schema, args, fn)`: return an MCP `tools/call` result dict with `"resultType": "complete"`:
  - arguments with errors: `{"resultType": "complete", "content": [{"type": "text", "text": "Invalid arguments: " + "; ".join(errors)}], "isError": True}`, and `fn` is **not** called;
  - `fn(**args)` raises: the same shape with the text `str(exception)`;
  - otherwise `fn` returned a dict: `content` is one text block with `json.dumps(result, sort_keys=True)`, `structuredContent` is the dict, and `isError` is `False`.

**Why this is a piece of the project.** The help-centre server of the project checks every argument before it touches the articles or the orders. With this check, a wrong call comes back as a clear `isError` result, the model fixes its call, and your tests can prove that nothing was run with bad input.

**What if** the check returned only the first error? The model would fix one thing, call again, get the next error, and call again: three round trips for three problems. Sending every error at once saves calls.

**What if** you trusted the schema to be enforced by the client? Some clients check, many do not, and an attacker calling your server directly never will. The server is the last place where a check can happen, so it must happen there.

*Adapted from the 01 Edu subject [object_to_json (DevOps Piscine, quest 6)](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/00-Piscines/piscine-devops/quest-06-python-data-and-files/object-to-json), rewritten for this course.*
