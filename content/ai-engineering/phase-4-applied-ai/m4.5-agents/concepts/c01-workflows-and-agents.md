---
id: c01
title: "Workflows and agents: what an agent is, and when you need one"
minutes: 60
---

## In plain words

A workflow is a recipe card in a restaurant kitchen: the cook follows the same steps every time, and the owner wrote them. An agent is the head chef who is told "make something good from what is in the fridge" and decides each step after tasting the last one. The head chef can handle surprises, but costs more, is slower and is harder to check. Most dishes need only a recipe card. The one thing to remember: if you can write the steps down, write a workflow, and keep the agent for the jobs where you cannot.

## Concept

In Module 4.4 the model called a tool or two and answered. An **agent** goes further: it is given a **goal** instead of a question, and it decides for itself, step by step, what to do next (which tool to call, what to read, when to stop) until the goal is reached. "Find out why customer complaints doubled this week and draft a summary for the manager" is an agent task: nobody can write the exact steps in advance, because each step depends on what the previous one found.

Most useful systems are **not** fully autonomous agents. They are **workflows**: fixed paths that you design, where a model does one well-defined job at each step. Anthropic's engineering guide "Building effective agents" draws the line clearly. In a workflow, **your code** decides the path. In an agent, **the model** decides the path. Workflows are cheaper, faster, easier to test and easier to trust. Agents are for problems where the path really cannot be known in advance, and where a wrong step is cheap to notice and fix.

## Deep dive

**Five workflow patterns** cover most real systems. Learn them before reaching for an agent.

1. **Prompt chaining.** Split a task into steps, each a model call whose output feeds the next, with a check in code between steps ("is the outline under 10 points?" before writing the full text). Use it when the task divides cleanly.
2. **Routing.** Classify the input first, then send it to the right handler: refunds to one prompt and tools, technical questions to another, greetings to a canned answer. Different cases get specialised prompts and cheaper models where possible.
3. **Parallelisation.** Run independent calls at the same time, then combine them: split a long document into parts (sectioning), or ask the same question several times and take a vote (voting), for example three independent checks that an answer is safe.
4. **Orchestrator and workers.** One model call breaks a task into subtasks it decides on the fly, worker calls handle each, and the orchestrator combines the results. Unlike sectioning, the subtasks are not known in advance.
5. **Evaluator and optimiser.** One call produces a draft, another judges it against clear criteria and gives feedback, and the loop repeats until the judge is satisfied or a limit is reached. It works when you can state what "good" means.

**The agent loop.** An agent is the tool loop of Module 4.4 with three additions: a goal instead of a question, **more autonomy** over how many steps it takes and which tools it uses, and **state** that persists across steps (what it has found, what it planned, what is left). In each step it observes (reads results), thinks (decides what to do), and acts (calls a tool), until it decides it is done or hits a limit.

**When to use an agent.** Ask four questions, in this order:

1. **Is the task complex enough?** If you can write down the steps, write a workflow.
2. **Is the task valuable enough?** Agents use many more tokens than a single call (Anthropic reported roughly four times more for agents and about fifteen times more for multi-agent systems than for chat). The result has to be worth that.
3. **Can the model do every part well?** If one step is beyond the model, the agent will fail there, repeatedly and expensively.
4. **What does a mistake cost, and how soon is it noticed?** Coding agents work well partly because tests catch mistakes quickly. An agent sending emails to customers has no such safety net.

**Compounding errors.** If each step succeeds 95% of the time, a task that needs 20 steps succeeds about 0.95²⁰ ≈ 36% of the time. Long agent runs fail more than their individual steps suggest. Shorter paths, checks after important steps, and the ability to recover from a bad step matter more than a slightly better model.

## Technical example

Routing and a prompt chain with a gate, with pretend model calls so the shape is clear:

```python
def classify(message):                      # stands in for a cheap model call
    text = message.lower()
    if "refund" in text or "charged" in text:
        return "billing"
    if "hello" in text or "thanks" in text:
        return "smalltalk"
    return "general"

def outline(topic):                         # step 1 of a chain
    return [f"What {topic} is", f"Why {topic} matters", f"How to start with {topic}"]

def gate(points):                           # a check in code between steps
    return 2 <= len(points) <= 5

def write(points):                          # step 2 of the chain
    return " ".join(f"{p}." for p in points)

for msg in ["I was charged twice", "Hello!", "Explain pgvector"]:
    print(msg, "->", classify(msg))

points = outline("vector search")
print(write(points) if gate(points) else "outline rejected, ask again")

steps, per_step = 20, 0.95
print(f"chance that all {steps} steps succeed: {per_step ** steps:.0%}")
```

It prints:

```text
I was charged twice -> billing
Hello! -> smalltalk
Explain pgvector -> general
What vector search is. Why vector search matters. How to start with vector search.
chance that all 20 steps succeed: 36%
```

Exercise 1 builds these patterns, plus voting and an evaluator loop, as reusable functions.

## Real-life scenario

A logistics startup in Lagos wants "an AI agent that handles customer complaints end to end". The team first builds a fully autonomous agent with fifteen tools. It works in demos and fails in production in creative ways: it refunds when it should apologise, apologises when it should escalate, and sometimes takes twelve steps to answer "where is my parcel?". They replace it with a **router** that sends each complaint to one of four workflows (tracking, damaged item, refund, other), each a short chain with checks, and keep a small agent only for the "other" bucket, where the steps cannot be predicted. Costs fall by two thirds and the escalation rate to human agents halves.

What if they had insisted on the single agent? Every new failure would need a new line in an ever-longer prompt, with no way to test one behaviour without affecting the others. Workflows put structure where the problem has structure; agents are for what is left.

## Common mistakes

- Building an agent when the steps could be written down as a workflow.
- Ignoring cost: an agent can make 10 to 50 model calls where a workflow makes 2.
- No checks between steps, so an early mistake carries through to the end.
- Long runs without limits, where small per-step error rates compound.
- Choosing a task where mistakes are expensive and noticed late.

## Check yourself

1. In one sentence each: what decides the path in a workflow, and in an agent?
2. Name the five workflow patterns and give an example of each.
3. What if each step of a 10-step agent succeeds 90% of the time? What is the chance the whole task succeeds?
4. Which of the four questions would rule out an agent for sending payment reminders to customers?
