# Worked examples: Agents

## Example 1. Workflow or agent?

| Task | Choice | Why |
|---|---|---|
| Classify 5,000 tickets and route each to a team | routing workflow | fixed steps, easy to check, cheap |
| Draft a reply, check it against policy, fix it | evaluator-optimiser workflow | one clear quality bar |
| "Find why refunds rose this month" | agent (plan and execute) | the next query depends on the last result |
| Research 30 suppliers and compare them | orchestrator with workers | broad, parallel, independent parts |
| Fix a failing test in a repository | agent with tests as feedback | many paths, but mistakes are caught quickly |
| Send payment reminders | workflow with approval | mistakes reach customers and cost trust |

**Scenario.** *A founder asks for "an autonomous agent that runs our support".* Most of it is the first two rows. Build those, measure them, and keep an agent for the questions that do not fit any workflow.

## Example 2. Reading an agent trace

| Step | Thought (short) | Action | Result |
|---|---|---|---|
| 1 | need this week's complaints | `search_tickets(week=51)` | 48 tickets |
| 2 | group them | `count_causes()` | late 30, damaged 12, other 6 |
| 3 | is "late" tied to a region? | `check_deliveries(cause="late")` | error: region required |
| 4 | check the largest region first | `check_deliveries(cause="late", region="lagos")` | 31% late, normally 9% |
| 5 | enough to answer | finish | "Complaints rose because late deliveries in Lagos tripled (31% against 9%)." |

**Scenario.** *The manager asks why the agent did not check Abuja.* The trace shows it stopped after the first region that explained the rise. If "check every region" matters, it belongs in the definition of done, not in hope.

## Example 3. What a multi-agent run costs

```python
orchestrator_calls, workers, calls_per_worker = 3, 8, 6
tokens_per_call = 4_000
price_per_million = 3.0            # an example input price in dollars
calls = orchestrator_calls + workers * calls_per_worker
tokens = calls * tokens_per_call
print(calls, "model calls,", f"{tokens:,} input tokens, about ${tokens / 1e6 * price_per_million:.2f}")
```

It prints:

```text
51 model calls, 204,000 input tokens, about $0.61
```

**Scenario.** *The same question answered by one well-planned agent takes 9 calls.* At 36,000 tokens it costs about a sixth as much. The multi-agent version is worth it only if its answers are clearly better on your evaluation set, for tasks where the extra quality pays.

## Example 4. A resume after a crash

| Step | Kind | Saved state before the crash | After restart |
|---|---|---|---|
| fetch statements | compute | done | skipped |
| reconcile | compute | done | skipped |
| write summary | compute | done | skipped |
| send email | effect | started, no result | called again with the same key; the email service returns the first message id |
| mark reconciled | effect | not started | runs once |

**Scenario.** *Operations asks whether the 2am restart sent duplicate emails.* The task states show `send email` started for 37 clients, and the email service's log shows 37 first sends and 12 repeated keys that were refused. No client got two emails.

## Example 5. A results table for an agent change

Five runs of each of 20 tasks, before and after a prompt change (an example result):

| Measure | before | after |
|---|---|---|
| success rate | 0.71 | 0.84 |
| pass@1 for the hardest task | 0.20 | 0.60 |
| mean steps | 9.4 | 6.1 |
| runs that tried a forbidden tool | 6 of 100 | 1 of 100 |
| mean cost per run | $0.12 | $0.08 |
| tasks that always succeed | 9 | 14 |

**Scenario.** *Someone argues the change is not worth it because the average only rose 13 points.* Read the rest of the table: fewer steps, lower cost, almost no forbidden actions, and five more tasks that now always work. Consistency is what users feel.
