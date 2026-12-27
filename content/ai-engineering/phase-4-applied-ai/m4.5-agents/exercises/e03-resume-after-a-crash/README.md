# E03. Resume after a crash without doing anything twice

**Scenario.** Every night an agent reconciles client statements and emails each client a summary. The server can restart at any moment, including in the middle of sending an email. You write the executor that saves the task's state after every step, resumes from where it stopped, and never sends the same email twice, even when it cannot tell whether the last send finished.

Only the Python standard library is needed. The store is a dict standing in for a database, so tests can "crash" the process and start a fresh executor on the same store.

**Task.** A plan is a list of steps `{"id", "kind": "compute" | "effect", "fn"}`, where `fn(inputs)` receives a dict of earlier steps' outputs and returns this step's output. An **effect** step's `fn` also receives the step's idempotency key: `fn(inputs, key)`.

Write `class Executor(task_id, plan, store)`:

- `self.state` is loaded from `store[task_id]` if present, else `{"done": {}, "started": []}`. `done` maps step id to output; `started` lists effect steps whose call began.
- `key(step_id)` returns `f"{task_id}:{step_id}"`.
- `run(crash_at=None)`: run the steps in order, skipping those in `done`. For each step:
  - **effect**: append the id to `started` and save **before** calling `fn`; then call `fn(inputs, key)`.
  - **compute**: call `fn(inputs)`.
  - If `crash_at == (step_id, "before")`, raise `Crash` before calling `fn` (after the effect step has been saved as started). If `crash_at == (step_id, "after")`, raise `Crash` after `fn` returns but **before** the output is saved.
  - Otherwise put the output in `done` and save.
  - Return the dict of all outputs when every step is done.
- "Save" means `store[task_id] = json.loads(json.dumps(self.state))` (a deep copy, as a database would hold).
- Define `class Crash(Exception)`.

The email service you are given refuses a key it has already seen and returns the first result again, which is what real payment and email services with idempotency keys do. Your executor must always pass the same key for the same step, across restarts.

**What if** you marked the email step "started" only after the call returned? A crash between the call and the save would leave no record, and the next run would send it again with a key it might generate differently. Save first, then act, then record the result.
