# E04. Prompt regression tests

**Scenario.** A teammate shortens the ticket prompt to save tokens. The answers still look fine in the three examples they tried. A week later, refunds are routed to "other" and nobody notices for days. Prompts are code: a change needs tests that run every time. You build the small harness that runs a list of cases through a model and checks each reply.

Only the Python standard library is needed. The tests give you two recorded models: the replies of the current prompt version, and the replies after the teammate's change. Real suites often run on such recordings (people call them cassettes), so that a test costs nothing and gives the same answer every time; you refresh them on purpose.

**Task.**

- `render(template, **values)`: fill a template written with `$name` placeholders (Python's `string.Template`). A missing value raises `KeyError`, so a typo never reaches the model as a literal `$name`.
- `check(assertion, reply)`: returns `(ok, message)`, with `message` empty when `ok`. Assertion types:
  - `{"type": "json_valid"}`: the reply is a JSON object.
  - `{"type": "json_field", "field": "category", "equals": "billing"}`: the reply is a JSON object and that field equals the value. Fails, not crashes, on invalid JSON.
  - `{"type": "contains", "text": "..."}` and `{"type": "not_contains", "text": "..."}`: case-insensitive.
  - `{"type": "max_words", "n": 40}`.
  - `{"type": "one_of", "values": ["yes", "no"]}`: the stripped reply, in lower case, is one of the values.
  - Any other type raises `ValueError`, so a typo in a test cannot pass silently.
- `run_suite(cases, model)`: each case has `name`, `template`, `values` and `assertions`. Render the prompt, call `model(prompt)` once per case, and check every assertion. Returns `{"total": n, "passed": n, "failures": [(case name, message), ...]}`. A case passes only if all its assertions pass; report every failed assertion.

The test file holds the 10 regression cases of the ticket prompt. The current prompt passes all ten; the shortened one must fail exactly the cases that it really broke.

**What if** your tests compared the whole reply text with a saved reply? Any harmless change in wording would fail, people would learn to update the saved texts without reading them, and the tests would stop protecting anything. Check what matters: the structure, the field values, what must and must not appear.
