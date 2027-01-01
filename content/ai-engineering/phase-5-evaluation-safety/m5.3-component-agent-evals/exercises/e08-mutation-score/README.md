# E08. Testing the tests: a mutation score

**Scenario.** You have an eval suite for a clinic booking agent, and it passes. That proves little: a suite that checks nothing passes too. So you plant bugs on purpose. Each **mutant** is a copy of the agent with one realistic bug (it books a slot that is taken, forgets the reminder text message, always says "Booked."). A good suite fails on every mutant. You write the runner that reports which checks caught which mutant, which mutants survived, and which checks never caught anything.

The agents and checks are plain Python functions, so no model is needed. Only the Python standard library is needed.

**Task.** In `solution.py`. A task is a dict with an `"id"`. An agent is a function `agent(task) -> state` (a dict). A check is a function `check(task, state) -> bool`; `checks` and `mutants` are dicts from a name to a function.

- `run_suite(agent, tasks, checks)`: run the agent on every task and every check on the result. Return a dict from each check name to the list of task ids where it returned `False`, in task order.
- `mutation_report(agent, mutants, tasks, checks)`: first run the suite on the correct `agent`; if any check fails, raise `ValueError` (a suite that fails on the correct agent cannot judge mutants). Then, for each mutant in name order, run the suite: it is **killed** if at least one check failed. Return `{"killed": {mutant: sorted names of the checks that failed}, "survivors": [names in order], "score": killed / number of mutants}` with the score rounded to 4 places (`0.0` with no mutants).
- `idle_checks(report, checks)`: the sorted names of the checks that appear in no killed mutant's list.

**Why this is a piece of the project.** The project is a mutation-tested suite: `suite_check.py` plants bugs in the clinic agent and expects your checks to catch them. This is the same loop, small enough to see all of it.

**What if** a mutant survives? Either the suite is missing a check (here: nothing compares the reply with the real bookings), or the mutant is harmless. Write the missing check, or explain in the report why the behaviour does not matter.

**What if** a check is idle? It may guard something no mutant touched yet, like politeness. Keep it if it protects a real failure from error analysis, and add a mutant that breaks it, so you know it works.
