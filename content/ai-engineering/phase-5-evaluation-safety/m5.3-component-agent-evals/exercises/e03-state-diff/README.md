# E03. State diff: what did the agent really change?

**Scenario.** A calendar agent's reply says "I moved your 3pm to 4pm". The reply is not evidence. The evidence is the calendar before and after the run. You write a diff of the two states, then use it to answer the two questions a state check asks: did the expected change happen, and did anything else change?

Only the Python standard library is needed.

**Task.** In `solution.py`. A state is a dict of records: `{record_id: {field: value, ...}}`.

- `diff(before, after)`: a list of changes, sorted by record id, then field. Each change is a tuple:
  - `("added", record_id)` for an id only in `after`;
  - `("removed", record_id)` for an id only in `before`;
  - `("changed", record_id, field, old, new)` for each field whose value differs in a record present in both. A field missing on one side counts as `None` there.
- `touched(changes)`: the set of record ids that appear in `changes`.
- `unexpected(changes, allowed)`: the changes whose record id is not in the set `allowed`, in the same order.
- `expected_change_made(changes, record_id, field, new)`: `True` if `changes` contains a `"changed"` entry for that record and field with that new value.
- `clashes(state)`: for records whose `"status"` is `"booked"`, the sorted list of `(day, start)` pairs that two or more records share.

**What if** your eval only checked that the expected change was made? An agent that moves your 3pm and also deletes your 5pm would pass.
