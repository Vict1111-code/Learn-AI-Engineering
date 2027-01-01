# E08. Run what can run at the same time

**Scenario.** One chat request at Kora does seven things: check the API key, run a moderation check, embed the question, look up the customer's orders, search the help articles, call the model and save the result. The first version did them one after another, 4.7 seconds in all. But moderation, embedding and the order lookup only need the API key; they do not need each other. Lesson 4 says: **parallelise independent work**. You write the planner that says when each step can start if everything that can overlap does, how long the request then takes, and which chain of steps decides that time (the **critical path**), so the team knows which step is worth making faster.

Only the Python standard library is needed.

**Task.** In `solution.py`. `steps` is a dict `{name: {"ms": duration, "after": [names it waits for]}}`.

- `schedule(steps)`: the earliest start time of every step, as a dict. A step with nothing to wait for starts at 0; any other step starts when the **last** of the steps it waits for has finished. There is no limit on how many steps run at once. Raise `ValueError` if a step waits for a name that is not in `steps`, or if steps wait for each other in a circle.
- `total_ms(steps)`: when the last step finishes (`0` for no steps).
- `sequential_ms(steps)`: the sum of all durations, the time if everything ran one after another.
- `critical_path(steps)`: the chain of steps, first to last, that decides the total. Start from the step that finishes last, then repeatedly go to the step it waited for that finished exactly when it started. When several steps qualify, take the one whose name comes first in alphabetical order. `[]` for no steps.
- `first_token_ms(steps, model_step, ttft_ms)`: with streaming, the user sees the first words `ttft_ms` after the model step starts. Return that moment.

**Why this is a piece of the project.** The project's latency target is for the whole request. This planner shows where the time goes before you cut anything: here the model is 95% of the critical path, so streaming (what the user feels) and shorter replies (the total) matter far more than a faster database.

**What if** you made the order lookup twice as fast? Nothing would change. It is not on the critical path: the request still waits for moderation. Speed up a step off the critical path and you have spent effort for no gain. Find the path first.

**What if** the moderation check ran **alongside** the model instead of before it, cancelling the reply if the question turns out to be unsafe? You would pay for a few model calls that get thrown away, and gain only 30 ms here: the model would still wait for the search, which ends at 170 ms instead of 200. Run your planner on the new plan before you accept a trade-off; the next-longest chain is often closer than it looks.

*Adapted from the 01 Edu subject [stock-exchange-sim](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/08-Full-Stack-Side-Branch/stock-exchange-sim), rewritten for this course.*
