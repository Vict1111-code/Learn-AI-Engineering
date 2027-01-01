# E06. Grading one tool call at a time

**Scenario.** Before you grade whole trajectories (E02), you want the agent's unit tests: for one conversation state, what should the **next** call be? Sometimes it is a specific call with specific arguments; sometimes it is no call at all, because the customer only said "thanks" or asked something no tool can answer. You write the grader that says exactly what went wrong with one step, so a failing test names the problem.

Only the Python standard library is needed.

**Task.** In `solution.py`. A call is `{"tool": str, "args": dict}`; `None` means "no tool call". `schema` maps a tool name to `{"required": {arg: type}, "optional": {arg: type}}` (either part may be missing), where a type is `"str"`, `"int"`, `"float"` or `"bool"`. A `"float"` accepts an int too; `"int"` and `"float"` never accept `True` or `False`.

- `valid_args(call, schema)`: the sorted list of problems, as strings: `"unknown tool NAME"` (and nothing else) if the tool is not in the schema; otherwise `"missing ARG"` for each required argument that is absent, `"unexpected ARG"` for each argument not in the schema, and `"ARG should be TYPE"` for each argument of the wrong type. `[]` if the call is valid.
- `grade_step(expected, actual, schema, loose=())`: check in this order and return the first that applies:
  1. `expected` is `None`: `"abstained correctly"` if `actual` is `None`, else `"should have abstained"`;
  2. `actual` is `None`: `"missed call"`;
  3. different tool: `"wrong tool"`;
  4. `valid_args(actual, schema)` is not empty: `"invalid args"`;
  5. different arguments: `"wrong args"`. Argument names must match exactly; for names in `loose`, two strings are equal if they match after `strip()` and `casefold()`;
  6. otherwise `"correct"`.
- `summary(grades)`: a dict counting each grade that occurs, plus `"accuracy"`: the share of `"correct"` and `"abstained correctly"`, rounded to 4 places (`0.0` for no grades).

**Why this is a piece of the project.** The clinic agent's suite needs single-step cases as well as outcome checks. When a planted bug sends `seats` as text, this grader says "invalid args" instead of a vague "failed".

**What if** you never test abstention? An agent that always calls some tool looks busy and scores well on every case that needs a call. The cases where the right answer is "no call" are the ones that catch it.

**What if** the clinic name comes from the customer's own typing? "yaba", "Yaba " and "YABA" are the same clinic. Make that argument loose, but keep ids and amounts strict: "K-1042" and "K-1043" are different orders.
