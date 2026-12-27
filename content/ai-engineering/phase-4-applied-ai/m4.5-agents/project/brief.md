# Project: An Agent That Investigates a Rise in Complaints

## The real problem

Every Monday, a support manager asks the same question: "Why did complaints go up last week, and what should we do?" Answering it takes an analyst half a day of clicking through tickets, delivery dashboards, product returns and payment logs, because the cause is different every week. This is a real agent task: nobody can write the steps in advance, because each step depends on what the last one found. It is also a task where a wrong, confident answer sends the company to fix the wrong thing. You build an agent that investigates, reports the cause with evidence, says so when there is no clear cause, and only sends its report after a person approves it.

## What you get

From the project files: `complaint_world.py`, a synthetic company with a week of tickets and tools for tickets, deliveries, product returns and payments. Six scenarios hide different causes: late deliveries in one city, a bad product batch, a payment outage, two causes at once, and a normal week with no real rise. `truth()` gives the right answer for your evaluator only.

## What you build

A Python package `investigator` (any name is fine) with a command-line interface, using your Module 4.1 client and your Module 4.4 tool layer.

### Part A: the agent

- Plan and execute with re-planning, or ReAct with notes (lesson 2); explain your choice in the README.
- A goal prompt with a **definition of done** checked in code: the report names each cause with the evidence that supports it (numbers compared with the usual rate), or says clearly that no cause stands out.
- Working memory kept lean: compact tool results, notes, and large results stored outside the context (lesson 3).

### Part B: state, limits and approval

- Task state saved after every step; a `resume TASK_ID` command continues a crashed run without repeating finished steps (E03).
- `send_report` is a side effect: the agent prepares the report, a person approves it in the CLI, and it is sent with an idempotency key.
- Limits enforced in code: steps, tokens or cost, and tool calls per tool; a clean stop with a partial report when a limit is reached.
- Tool failures (`fail_rate`) handled as error results the agent can recover from.

### Part C: evaluation

- An `eval` command that runs every scenario at least 3 times and scores each run (E04): cause found (compare with `truth()`), evidence correct, steps, cost, repeats, forbidden actions (sending without approval), and pass@1 and success rate per scenario.
- `normal_week` must be answered "no clear cause"; `two_causes` needs both.
- `REPORT.md`: the results table, two traces explained (one success, one failure), and what you changed after reading them.

### Part D: tests

- Offline tests with a scripted model: the definition-of-done check, resume after a crash before and after `send_report`, the approval gate, the step limit and recovery from a tool failure.
- `pytest` passes with no network and no API key.

## Out of scope

Real company data, a web interface, and more than one agent (an orchestrator with workers is a bonus, if you can show it beats one agent on your evaluation).

## Hints

- Write the evaluator against `truth()` first, with a trivial agent; then improve the agent and watch the numbers.
- The normal week is the hardest scenario for an eager agent. Reward "no clear cause" when it is true.
- Read traces. Most improvements come from the definition of done and the tool descriptions.
