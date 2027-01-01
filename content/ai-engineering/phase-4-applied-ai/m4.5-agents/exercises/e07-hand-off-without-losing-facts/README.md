# E07. Hand off without losing facts, and without ping-pong

**Scenario.** A telecom's support chat starts with a front-desk agent that hands customers to specialists: `billing`, `network` and `sim`. Two complaints keep coming back. Customers say "I already gave you my number!" because a hand-off summary dropped it. And some chats bounce: billing sends the customer to network, network sends them back to billing, and nobody answers. You write the hand-off runner that every conversation goes through, with the rules in code.

Only the Python standard library is needed. The agents are plain functions, so they can be faked in tests and replaced by model calls later.

**Task.** Write `run_handoffs(message, agents, start, keep=(), max_steps=6)`. `agents` maps a name to a function `agent(view)` that returns either `{"reply": text}` or `{"handoff": name, "summary": text}`. `keep` is a list of facts (strings such as a phone number or a ticket id) that every hand-off summary must contain.

Each call gets a **new** dict `view = {"message", "notes", "from", "error"}`: the customer's first message, the list of hand-off summaries so far (oldest first), the name of the agent that handed over (`None` at the start) and an error text or `None`.

1. Start with `start`. Every call to an agent is one step, and `path` records the name of the agent called at each step.
2. A **reply** ends the run with status `"answered"`.
3. A **hand-off** to a name that is not in `agents` ends the run with status `"unknown_agent"`.
4. A hand-off whose summary is missing any of the `keep` facts is **refused**: call the **same** agent again, with the same notes and `from`, and `error` set to `"handoff summary must mention: "` followed by the missing facts in `keep` order, joined by `", "`.
5. A hand-off to an agent that was **already called** in this run (the start included) ends the run with status `"loop"`.
6. Otherwise the summary is appended to the notes, `from` becomes the current agent, `error` becomes `None`, and the target is called next.
7. After `max_steps` steps without an answer, status `"step_limit"`.

Return `{"status", "reply", "path", "handoffs"}`, where `reply` is the reply text or `None`, and `handoffs` counts the hand-offs that were accepted.

**Why this is a piece of the project.** The project brief counts an orchestrator or a hand-off between agents as a bonus, if you can show it beats one agent. Lesson 4 warns that hand-off summaries are where details disappear, and that agents can pass work around forever. If you try the bonus, these rules are what make it safe to measure.

**What if** you let a hand-off back to an earlier agent through, because "maybe it has new information now"? Then two agents that each think the other is responsible will bounce the customer until the step limit, spending tokens at every step. If a real case needs a second visit, make it a reply that asks a person.

**What if** the summary is refused every time? The step limit ends the run. A refused hand-off costs a step, so an agent that never learns still stops.
