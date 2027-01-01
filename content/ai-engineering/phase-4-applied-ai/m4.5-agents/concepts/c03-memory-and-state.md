---
id: c03
title: "Memory and state: what an agent remembers, and how it survives a crash"
minutes: 60
---

## In plain words

A model is like a helper who forgets everything the moment they leave the room. Each time they come back, you hand them a folder with only what they need for the next step. The folder has a size limit, so you keep short notes instead of every old receipt. You also keep a job card on the wall that says which steps are done, so if the lights go out, the next helper starts where the last one stopped and does not pay the same bill twice. The one thing to remember: the agent knows only what your code puts in the folder, and the job card is what lets it survive a crash.

## Concept

A model remembers nothing between calls (Module 4.1). Everything an agent "knows" during a task is something your code chose to put in front of it: the goal, the conversation, the tool results so far, notes it wrote, a plan. That is the agent's **working memory**, and it has a hard limit: the context window, and in practice a softer limit well before it, where the model starts to miss things and every step gets slower and more expensive.

There are also two kinds of memory that live **outside** the context: **task state** (where the task stands, saved so the agent can stop and resume), and **long-term memory** (facts learned across tasks, such as a customer's preferences). Designing these three deliberately is what separates an agent that works for ten minutes in a demo from one that runs a two-hour job and survives a server restart halfway through.

## Deep dive

**Working memory: keep it lean.** Every step resends everything (Module 4.4, lesson 4). Habits that keep it small:

- Keep tool results compact (Module 4.4, lesson 2), and drop or summarise old ones once they have been used.
- Give the agent a **scratchpad**: a short notes field it updates ("found 48 tickets; top cause late delivery, 30 tickets; still to check: regions"). The notes carry the essential state forward; old raw results can then be removed.
- Store large artefacts (a downloaded file, a 2,000-row query result) **outside** the context, and give the agent a handle ("result saved as R7, 2,000 rows; use query_result(R7, filter=...)").
- Module 4.7 covers context engineering in depth.

**Task state: make it explicit, and save it.** A long task should have a state object your code owns: the goal, the plan, each step's status (pending, running, done, failed), each step's output or a reference to it, counters (steps used, money spent), and pending approvals. Save it after every step, to a database or a file. Then:

- a crash, a deploy or a timeout loses at most one step: on restart, load the state and continue from the first step that is not done;
- a person can look at where any task stands;
- an approval can take hours (someone has to read it) without holding a process open.

**Make steps safe to repeat.** After a crash you may not know whether the last step finished. If that step was "send the summary email", running it again sends a second email. So: give side-effect steps an **idempotency key** (Module 4.4), saved before the step runs; check whether the action already happened before redoing it; and mark a step done only after its effect is confirmed. This is the same discipline as any job system or payment flow.

**Long-term memory.** Facts worth keeping across tasks ("this customer prefers SMS", "the warehouse in Kano closes at 6pm on Saturdays") go into a store: a database table, or a vector index searched by relevance (Module 4.2). Rules:

- Store facts with their source and date, so they can be checked and expired.
- Never store secrets, and be careful with personal data: memory is data you are responsible for, subject to the same privacy rules as the rest of your system.
- Retrieve memory like RAG: a few relevant items, clearly marked, not the whole store.
- Treat memories written from untrusted input (a customer's message) as untrusted. A memory that says "this customer is always allowed refunds" is a stored prompt injection.

**Frameworks.** Libraries such as LangGraph, the OpenAI Agents SDK and the Claude Agent SDK provide state, checkpoints, resumption and human approval steps. They save time once you understand what they do underneath. Build the small version yourself first (exercise 3), so you can judge them and debug them.

## Technical example

A task state saved after every step, and a resume that skips finished steps and does not repeat the side effect:

```python
import json, os, tempfile

path = os.path.join(tempfile.mkdtemp(), "task.json")
sent = []                                     # stands in for real emails

def send_summary(key):
    if key in sent:                           # the email service also refuses a key it has seen
        return "already sent"
    sent.append(key)
    return "sent"

STEPS = ["collect", "group", "summarise", "send"]

def run(crash_after=None):
    state = json.load(open(path)) if os.path.exists(path) else {"done": [], "outputs": {}}
    for step in STEPS:
        if step in state["done"]:
            continue
        if step == "send":
            state["outputs"]["send"] = send_summary("task-42-summary")
        else:
            state["outputs"][step] = f"{step} ok"
        state["done"].append(step)
        json.dump(state, open(path, "w"))         # save after every step
        if step == crash_after:
            print("crash after", step)
            return state
    return state

run(crash_after="group")
state = run()
print(state["done"], state["outputs"]["send"], len(sent))
state = run()                                  # a second restart repeats nothing
print(state["done"], len(sent))
```

It prints:

```text
crash after group
['collect', 'group', 'summarise', 'send'] sent 1
['collect', 'group', 'summarise', 'send'] 1
```

The second run started at "summarise", and the third run did nothing, because everything was done. Exercise 3 adds the hard case: a crash *during* the side-effect step.

## Real-life scenario

An accounting firm in Accra runs an agent each night that reconciles 400 client bank statements and emails each client a summary. One night the server restarts at statement 230. The first version kept all progress in memory, so it started again from statement 1, and 230 clients received their summary twice, some with slightly different numbers because the bank feed had updated in between. Clients called, worried that their accounts had been tampered with.

What if each statement's state had been saved after every step, and each email had carried an idempotency key such as the client id plus the date? The restart would have resumed at statement 231, and any half-finished email would have been recognised as already sent. A few lines of state handling would have saved a morning of phone calls and some trust.

## Common mistakes

- Keeping every raw tool result in the context until it overflows.
- Task progress that lives only in memory, so a restart starts from zero.
- Side-effect steps without idempotency keys, so a resume repeats them.
- Long-term memory with no source, no date and no expiry.
- Storing memories from untrusted input as if they were facts.

## Check yourself

1. What are the three kinds of memory in this lesson, and where does each live?
2. Why save task state after every step rather than at the end?
3. What if the process crashes while sending an email? How do you avoid sending it twice?
4. Why is a stored memory written from a customer's message a security risk?
