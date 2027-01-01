---
id: c02
title: "Planning and reasoning: ReAct, plan-and-execute and reflection"
minutes: 65
---

## In plain words

Think of a market trip. You can walk in and decide at each stall what to buy next, which adapts well but can wander. You can write a shopping list at home and follow it, changing it only when a stall has run out. Or you can come home, look at what you bought, and go back for what is missing. These are the three ways an agent decides: step by step, plan first, or check and try again. The one thing to remember: whatever the agent thinks, your code decides how many steps it gets and when it must stop.

## Concept

An agent has to decide what to do next, again and again. How it decides is its **control strategy**. Three strategies cover most agents you will meet:

- **ReAct** (reason and act): at each step, think briefly about the situation, choose one action, look at the result, and repeat. It adapts well to surprises, and can wander.
- **Plan and execute**: first write a plan of steps, then carry it out, changing the plan only when something unexpected happens. It is cheaper, easier to check and easier to show a person, and it needs the task to be plannable.
- **Reflection**: after a draft or a failed attempt, the agent (or a second model) criticises the result and tries again with the criticism in mind.

Modern "reasoning" models do much of the thinking inside a single call, which makes each step better. They do not remove the need for a control strategy: your code still decides how many steps are allowed, when to re-plan, and when to stop.

## Deep dive

**ReAct.** Introduced in a 2022 paper by Yao and others, ReAct interleaves *thoughts* ("the customer says the parcel is late; first I need the order id"), *actions* (a tool call) and *observations* (the tool result). Writing the thought before the action tends to improve the choice of action, and the trace is readable by a person afterwards. With native tool calling (Module 4.4) you do not need the old text format with "Action:" lines; the model's text and its tool calls play the same roles. The weaknesses: it is greedy (each step only looks one step ahead), it can loop, and long traces fill the context.

**Plan and execute.** A planner call writes a numbered plan, often as structured output: steps, the tool for each, and what each step should produce. An executor (a cheaper model, or plain code) runs the steps. After each step, code checks the result against what was expected. If a step fails or reveals something new, a **re-plan** call updates the remaining steps. Advantages: the plan can be shown to a person before anything happens (useful for approval, Module 4.4 lesson 3), the expensive model is called only a few times, and steps without dependencies can run in parallel. Weakness: a plan written before seeing any data can be wrong, so you need re-planning, and a limit on it.

**Reflection and self-critique.** The evaluator-optimiser workflow of lesson 1, used inside an agent. After an attempt, the agent asks: did this meet the goal? What went wrong? It writes the lesson down ("the search returned old tickets; filter by date first") and tries again. The Reflexion paper (Shinn and others, 2023) showed agents improving across attempts by keeping such notes. Reflection helps most when there is **real feedback**: a failing test, a tool error, a checker's verdict. Asking a model whether its own answer is good, with no outside signal, helps much less, and can make it more confident in a wrong answer.

**Decomposition.** Big goals become manageable when broken into subgoals that each can be checked: "find this week's complaints", "group them by cause", "check the top cause against delivery data", "write the summary". Good subgoals have a clear **done** test. The plan in plan-and-execute is a decomposition; so is the orchestrator's split in the orchestrator-workers pattern.

**Giving the agent a good start.** Most agent failures trace back to the first prompt: an unclear goal, no definition of done, no limits stated, no examples of good behaviour. A strong agent prompt says: the goal; what a finished result looks like; the tools and when to use each; the limits (steps, money, what it must never do); and when to stop and ask a person.

## Technical example

A plan as data, executed by code that checks each step and re-plans once when a step fails:

```python
plan = [
    {"step": 1, "tool": "search_tickets", "args": {"week": "2026-W51"}, "expect": "tickets"},
    {"step": 2, "tool": "group_by_cause", "args": {}, "expect": "groups"},
    {"step": 3, "tool": "check_deliveries", "args": {"cause": "late"}, "expect": "delivery_stats"},
]

def run_tool(name, args, state):
    if name == "search_tickets":
        return {"tickets": 48}
    if name == "group_by_cause":
        return {"groups": {"late": 30, "damaged": 12, "other": 6}}
    if name == "check_deliveries":
        if "region" not in args:
            raise ValueError("check_deliveries needs a region")
        return {"delivery_stats": {"late_share": 0.31}}

def replan(failed_step, error):            # stands in for a model call that rewrites the remaining steps
    return [dict(failed_step, args={**failed_step["args"], "region": "lagos"})]

state, todo, replans = {}, list(plan), 0
while todo:
    step = todo.pop(0)
    try:
        out = run_tool(step["tool"], step["args"], state)
        assert step["expect"] in out, f"step {step['step']} did not produce {step['expect']}"
        state.update(out)
        print("done", step["step"], step["tool"])
    except (ValueError, AssertionError) as e:
        if replans == 1:
            print("stop: second failure after re-planning:", e)
            break
        replans += 1
        print("re-plan after:", e)
        todo = replan(step, e) + todo
print(sorted(state))
```

It prints:

```text
done 1 search_tickets
done 2 group_by_cause
re-plan after: check_deliveries needs a region
done 3 check_deliveries
['delivery_stats', 'groups', 'tickets']
```

Every step has a stated expectation that code checks, and re-planning is limited. Exercise 2 builds a ReAct-style loop; exercise 3 adds checkpoints so a long plan survives a crash.

## Real-life scenario

A data team in Nairobi builds an agent that answers business questions from the sales database. With pure ReAct, a question like "why did revenue drop in March?" leads to 30 or more small queries, each chosen one at a time, many of them repeating earlier ones, and a final answer that misses the obvious cause (one large client paused orders). The team switches to plan and execute: the agent first writes a plan (revenue by month, by client, by product; compare March with February; check the largest changes), shows it to the analyst, then runs it. Answers get faster, cheaper, and easier to check, and the analyst can correct the plan before any query runs.

What if they had added reflection without real feedback, by asking the agent "is your answer good?" at the end? It would have said yes. Reflection pays off when something outside the model, here a check that the explained drop adds up to the real drop, can say no.

## Common mistakes

- Using ReAct for long, plannable tasks, so the agent wanders and repeats itself.
- Plans with no expected result per step, so nobody notices when a step quietly fails.
- Unlimited re-planning, which is just another loop.
- Reflection with no outside signal, which mostly adds cost and confidence.
- A first prompt with no definition of done, no limits and no stopping rule.

## Check yourself

1. What are the three parts of each ReAct step?
2. Give two advantages of plan and execute over ReAct, and one weakness.
3. What if your agent's self-critique always says "looks good"? What would make reflection useful?
4. Write a definition of done for "summarise this week's complaints for the manager".
