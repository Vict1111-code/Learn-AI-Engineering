---
id: c04
title: "Multi-agent systems: orchestrators, workers and handoffs"
minutes: 55
---

## In plain words

A busy bus park has a manager who sends touts to find passengers for different routes, and each tout comes back with a short count, not the life story of every passenger. That is an orchestrator with workers. A call centre that transfers you from the front desk to billing is a handoff. More people can cover more ground at once, but every extra person costs money, and messages get lost when they are passed along. The one thing to remember: use several agents only when the job really splits into independent parts, and give each one a complete, clear brief.

## Concept

A **multi-agent system** splits work across several model-driven components, each with its own instructions, tools and context. One common shape is an **orchestrator** that plans and delegates to **workers** (sub-agents), each working on a piece in its own clean context, and then combines what they return. Another is a **handoff**: a front-line agent passes the conversation to a specialist, the way a call centre transfers you to billing.

Multi-agent systems can do things one agent struggles with, especially **broad** tasks that split into many independent parts, such as researching ten companies or reviewing fifty documents. They also cost much more, are harder to debug, and fail in new ways (workers duplicating each other, losing details in hand-offs, an orchestrator trusting a worker's wrong answer). Use them when the task's shape calls for them, not because the diagram looks impressive.

## Deep dive

**Why split at all?** Three real reasons:

1. **Parallel breadth.** Ten workers can each research one company at the same time; one agent would do them one after another and fill its context with all ten.
2. **Clean contexts.** Each worker sees only what its subtask needs, so its attention is not diluted by the others' material. The orchestrator sees only the workers' short reports.
3. **Specialisation.** A worker can have tools and instructions for one job (a SQL analyst, a writer, a checker) that would confuse a generalist.

Anthropic's write-up of its multi-agent research system reported large gains on broad research questions, and token use around fifteen times that of a chat. That trade only makes sense for valuable tasks.

**Designing the orchestrator.** It must give each worker a **complete brief**: the objective, the output format, the tools to use, the boundaries (what not to do, how much effort to spend), and where its piece fits in the whole. A vague brief ("research the market") produces duplicate work and gaps. It should also scale effort to the task: one worker for a simple lookup, several for a broad comparison.

**Workers.** Each is an agent or a workflow in its own right, with its own step limit and budget. It returns a **compact, structured result** (findings, sources, confidence, open questions), not its whole transcript. Long reports from many workers can overflow the orchestrator.

**Handoffs.** A routing agent hands the conversation to a specialist and passes along a short summary of what is known. The receiving agent must not lose what the customer already said ("I already gave you my order number"). Hand-off summaries are a common place for details to disappear; test them.

**Failure modes to expect.**

- Duplicated work, from overlapping briefs.
- Errors that **spread**: a worker's wrong figure becomes the orchestrator's confident conclusion. Ask workers for sources, and check important claims.
- Runaway cost: an orchestrator that spawns workers without a limit.
- Hard debugging: you need traces that link every worker's steps to the parent task (Module 5.4).
- Security: a worker that reads untrusted text can pass an injected instruction up to the orchestrator in its report. Treat worker reports as data, like any tool result.

**Do you need a framework?** Many teams start with plain code: the orchestrator is a function that calls the model for a plan, starts worker loops with `asyncio.gather`, and calls the model again to combine. Frameworks (LangGraph, the OpenAI Agents SDK, the Claude Agent SDK, CrewAI and others) add state graphs, handoffs, tracing and checkpointing. Choose one when you need those features, and keep the agent logic understandable without it.

## Technical example

An orchestrator that splits a broad task into briefs, runs workers in parallel with a limit, and combines their structured results:

```python
import asyncio

async def worker(brief):
    await asyncio.sleep(0.01)                  # stands in for a worker agent's tool loop
    stock = {"Lagos": 120, "Abuja": 45, "Kano": 0, "Enugu": 30}
    city = brief["city"]
    return {"city": city, "units": stock[city], "source": f"inventory/{city.lower()}", "confidence": "high"}

async def orchestrate(goal, cities, max_workers=3):
    briefs = [{"objective": goal, "city": c, "format": "city, units, source", "limit": "one inventory lookup"}
              for c in cities]
    sem = asyncio.Semaphore(max_workers)       # never more than 3 workers at once
    async def limited(b):
        async with sem:
            return await worker(b)
    results = await asyncio.gather(*(limited(b) for b in briefs))
    out_of_stock = [r["city"] for r in results if r["units"] == 0]
    total = sum(r["units"] for r in results)
    return {"total": total, "out_of_stock": out_of_stock, "sources": [r["source"] for r in results]}

print(asyncio.run(orchestrate("count Augmentin 625 packs", ["Lagos", "Abuja", "Kano", "Enugu"])))
```

It prints:

```text
{'total': 195, 'out_of_stock': ['Kano'], 'sources': ['inventory/lagos', 'inventory/abuja', 'inventory/kano', 'inventory/enugu']}
```

Each worker got a complete brief and returned a small structured result with its source. The orchestrator never saw the workers' internal steps, only their answers.

## Real-life scenario

A consulting team in Johannesburg builds a multi-agent system to write market reports: a planner, five researcher agents, a writer and an editor. The first reports are long and impressive and contain figures that contradict each other, because two researchers looked up market size from different years and the writer merged both. The fix is not more agents: the orchestrator's briefs now name the year and the source type, researchers must return a source for every number, and a checker step compares overlapping figures before the writer sees them.

What if they had used one agent with a good plan instead? For a five-section report it might well have been just as good at a fraction of the cost. They kept the multi-agent design only for the reports that cover twenty or more companies, where parallel research really saves hours.

## Common mistakes

- Using several agents for a task one agent or a workflow handles well.
- Vague briefs, so workers overlap or leave gaps.
- Workers returning whole transcripts instead of compact, structured results.
- Trusting worker results without sources or checks.
- No limit on the number of workers or their budgets.
- Handoffs that drop what the customer already said.

## Check yourself

1. Give three reasons to split a task across workers.
2. List five things a good worker brief contains.
3. What if two workers return different numbers for the same fact? What should the orchestrator do?
4. Why should a worker's report be treated like an untrusted tool result?
