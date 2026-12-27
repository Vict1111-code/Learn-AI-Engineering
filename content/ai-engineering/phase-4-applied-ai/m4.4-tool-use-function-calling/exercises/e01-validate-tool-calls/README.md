# E01. Validate every tool call before it runs

**Scenario.** Your delivery company's assistant can call `get_order_status`, `list_orders` and `reschedule_delivery`. Even with strict schemas at the provider, your server checks every call itself, because a malformed or out-of-range call must never reach your database, and because a clear error lets the model fix its own mistake on the next step.

Only the Python standard library is needed. You implement a small part of JSON Schema.

**Task.**

- `validate(value, schema, path="$")` returns a list of error strings (empty when valid). Support:
  - `type`: `"object"`, `"string"`, `"integer"`, `"number"`, `"boolean"`, `"array"`. `True` and `False` are **not** integers or numbers. An integer is a valid `"number"`.
  - for objects: `properties`, `required`, and `additionalProperties: false` (extra keys are errors);
  - for strings: `enum`, `pattern` (the whole string must match, use `re.fullmatch`), `minLength`, `maxLength`;
  - for numbers: `minimum`, `maximum`;
  - for arrays: `items` (validate each element) and `maxItems`.
  - Stop checking a value's other rules once its type is wrong.
  - Error strings look like `"$.order_id: does not match ^ORD-[0-9]{6}$"`, `"$.days: must be <= 7"`, `"$: missing required field order_id"`, `"$: unexpected field note"`, `"$.items[1]: must be integer"`. Use exactly the forms shown in the tests.
- `parse_call(name, arguments_json, tools)`: `tools` maps names to schemas. Return `(args, errors)`. An unknown tool gives `(None, ["unknown tool NAME"])`; arguments that are not valid JSON, or not a JSON object, give `(None, ["arguments are not a JSON object"])`; otherwise the parsed dict and `validate(args, schema)`.
- `error_result(errors)`: the text sent back to the model: `"Invalid arguments: "` followed by the errors joined with `"; "`, then `" Fix the arguments and call the tool again."`.

**What if** you only checked types? `reschedule_delivery` with `days_from_now: 365` is a perfectly good integer, and your riders would get a delivery slot a year away. Ranges and formats are where most real mistakes hide.
