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

## Example 6. An agent loop with a step budget and a repeat rule

The model is faked with a few lines of Python, so the loop itself is what you see. It keeps asking for the same search. The loop refuses a third identical call, tells the model why, and stops anyway at the step budget.

```python
def fake_model(step, last):
    # A scripted "model": it keeps asking for the same search until told to stop.
    if last and last.get("error"):
        return {"action": "finish", "answer": "Stopped early: " + last["error"]}
    if step < 2:
        return {"action": "tool", "tool": "count_tickets", "args": {"week": "W51"}}
    return {"action": "tool", "tool": "search_tickets", "args": {"week": "W51"}}


def run(max_steps, max_repeats=2):
    seen, last, trace = [], None, []
    for step in range(max_steps):
        move = fake_model(step, last)
        if move["action"] == "finish":
            trace.append("finish")
            return trace, move["answer"]
        call = (move["tool"], str(move["args"]))
        if seen[-max_repeats:] == [call] * max_repeats:
            last = {"error": f"{move['tool']} repeated {max_repeats + 1} times"}
            trace.append("refused")
            continue
        seen.append(call)
        last = {"ok": True}
        trace.append(move["tool"])
    return trace, "step limit reached"


for limit in (3, 8):
    trace, answer = run(limit)
    print(limit, "steps:", " > ".join(trace))
    print("   ", answer)
```

It prints:

```text
3 steps: count_tickets > count_tickets > search_tickets
    step limit reached
8 steps: count_tickets > count_tickets > search_tickets > search_tickets > refused > finish
    Stopped early: search_tickets repeated 3 times
```

**Scenario.** *With a budget of 3 steps the run stops before the repeat rule is needed.* That is fine: the report says "step limit reached", and the task state shows what was done. With 8 steps, the refusal goes back to the model as an error result, exactly like a tool error in Module 4.4, and the model finishes.

*What if* the repeat rule lived only in the prompt ("never repeat a call")? A confused model would ignore it at the worst moment. In code, it cannot. Exercise 8 builds the full guard.

## Example 7. Why long runs fail more than their steps suggest

Lesson 1's compounding errors, in numbers: each step is right 95% of the time, and a run succeeds only if every step is right. Then the same 20 steps with a check after every 5 and one retry of a failed block.

```python
p = 0.95                      # chance that one step is right
for steps in (5, 10, 20, 40):
    print(f"{steps:>2} steps: {p ** steps:.0%} of runs finish without a wrong step")

# A check after every 5 steps catches a bad step, and the agent redoes those 5 steps once.
block = p ** 5
with_checks = (block + (1 - block) * block) ** 4
print(f"20 steps with a check every 5 and one retry: {with_checks:.0%}")
```

It prints:

```text
 5 steps: 77% of runs finish without a wrong step
10 steps: 60% of runs finish without a wrong step
20 steps: 36% of runs finish without a wrong step
40 steps: 13% of runs finish without a wrong step
20 steps with a check every 5 and one retry: 81%
```

**Scenario.** *A teammate says "our steps are 95% right, so the agent is 95% right".* Over 20 steps it is about 36%. The cheapest fix is not a better model but checks between steps: with a check every 5 steps and one retry, the same agent reaches about 81%.

*What if* the check itself is a model that is wrong sometimes? Then the gain is smaller, which is why lesson 2 says reflection works best with real feedback: a test, a tool error, a rule checked in code.

## Example 8. Reflection with real feedback

The writer is a fake model that fixes whatever it is told about. The checker is code: the report must name a cause with numbers and suggest an action. The loop has a limit of 3 attempts.

```python
def draft(attempt, feedback):
    # A fake writer model: each attempt fixes the point it was told about.
    text = "Complaints rose 40% last week."
    if "cause" in feedback:
        text += " The cause is late deliveries in Lagos (31% late, usually 9%)."
    if "action" in feedback:
        text += " Suggested action: ask the Lagos courier for a daily late report."
    return text


def checker(text):
    # Real feedback: rules checked in code, not the model's opinion of itself.
    missing = []
    if "cause is" not in text:
        missing.append("cause")
    elif "%" not in text.split("cause is")[1]:
        missing.append("numbers for the cause")
    if "action" not in text.lower():
        missing.append("action")
    return missing


feedback, attempt = "", 0
while True:
    attempt += 1
    text = draft(attempt, feedback)
    problems = checker(text)
    print(f"attempt {attempt}: missing {problems or 'nothing'}")
    if not problems or attempt == 3:
        break
    feedback += " " + " ".join(problems)
print(text)
```

It prints:

```text
attempt 1: missing ['cause', 'action']
attempt 2: missing nothing
Complaints rose 40% last week. The cause is late deliveries in Lagos (31% late, usually 9%). Suggested action: ask the Lagos courier for a daily late report.
```

**Scenario.** *Why not ask the writer "is your report good?"* It would say yes to the first attempt, which has no cause and no action. A checker in code gives feedback that is specific and true, and the second attempt uses it. This is the evaluator-optimiser pattern of lesson 1, inside an agent.

*What if* the checker can never be satisfied, because two rules contradict each other? The limit of 3 attempts ends the loop, and the run reports the last draft with what is still missing.

## Example 9. Plan and execute with one re-plan

Four steps with dependencies. Code always runs the first step whose needs are done. The returns tool is down today, so the planner (faked) is asked once for a new plan for the steps that are left.

```python
plan = [
    {"id": "s1", "tool": "count_tickets", "needs": []},
    {"id": "s2", "tool": "delivery_stats", "needs": ["s1"]},
    {"id": "s3", "tool": "product_returns", "needs": ["s1"]},
    {"id": "s4", "tool": "write_report", "needs": ["s2", "s3"]},
]
broken = {"product_returns"}          # this tool is down today


def replan(failed):
    # A fake planner: drop the failed step and let the report go on without it.
    print("  re-plan after", failed)
    return [{"id": "s4b", "tool": "write_report", "needs": ["s2"]}]


done, order, replans = set(), [], 0
todo = list(plan)
while todo:
    step = next(s for s in todo if set(s["needs"]) <= done)
    if step["tool"] in broken:
        if replans == 1:
            print("  give up:", step["id"], "failed again")
            break
        replans += 1
        todo = replan(step["id"])
        continue
    done.add(step["id"])
    order.append(step["id"])
    todo.remove(step)
print("ran", order, "with", replans, "re-plan")
```

It prints:

```text
  re-plan after s3
ran ['s1', 's2', 's4b'] with 1 re-plan
```

**Scenario.** *The manager asks why the report has no returns data.* The trace shows `s3` failed, one re-plan replaced the rest of the plan, and the report was written from tickets and deliveries only. The report should say so in one sentence, so nobody reads it as "returns were normal".

*What if* the new plan had failed too? The executor gives up after one re-plan instead of asking again and again. Exercise 6 builds this executor with checks, results passed between steps and a cycle check.
