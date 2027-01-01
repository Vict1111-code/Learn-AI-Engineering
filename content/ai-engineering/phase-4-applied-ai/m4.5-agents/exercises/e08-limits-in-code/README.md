# E08. Limits in code: steps, money, tools, repeats and forbidden actions

**Scenario.** Last month an agent at your company called `search_tickets` with the same arguments forty times in a row, and another one spent 30 dollars on a question worth 30 cents. The prompt said "do not repeat yourself" and "be economical". Prompts are requests; limits are code. You write the guard that the agent loop asks before every tool call. It says yes, or it gives the reason to stop, and once it has said stop it keeps saying stop.

Only the Python standard library is needed.

**Task.** Write `class RunGuard` with:

- `RunGuard(max_steps, max_cost, max_calls_per_tool=None, repeat_limit=3, forbidden=())`. `max_calls_per_tool` is a dict from tool name to a limit (tools that are not in it have no limit of their own).
- `check(tool, args, cost)`: called **before** a tool call that would cost `cost` dollars. Return `None` to allow it, or a reason string to stop. Apply the rules in this order and return the first that matches:
  1. the run has already been stopped: return the same reason as before;
  2. `tool` is in `forbidden`: `"forbidden: TOOL"`;
  3. the call would be step number `max_steps + 1`: `"step_limit"`;
  4. the money spent plus `cost` would be above `max_cost` (compare `round(spent + cost, 6) > max_cost`): `"cost_limit"`;
  5. this tool has already been allowed as many times as its limit: `"tool_limit: TOOL"`;
  6. the last `repeat_limit - 1` allowed calls were all this same tool with the same arguments (compare arguments with `json.dumps(args, sort_keys=True)`), so this would be the `repeat_limit`-th identical call in a row: `"repeating: TOOL"`.

  Any reason stops the run for good. If the call is allowed, count the step, add the cost, count the call for this tool and remember the call for the repeat rule.
- `report()`: return `{"steps", "spent", "calls", "stopped"}`: the number of allowed calls, the money spent rounded to 6 places, a dict of allowed calls per tool, and the stop reason or `None`.

**Why this is a piece of the project.** Part B asks for "limits enforced in code: steps, tokens or cost, and tool calls per tool; a clean stop with a partial report when a limit is reached". This class is those limits. Your agent loop calls `check` before each tool, and when it gets a reason, it stops, saves its state and writes the partial report.

**What if** you checked the cost after the call instead of before? The call that breaks the budget would already be paid for. Checking before, with the expected cost, means the budget is a real ceiling.

**What if** the agent calls the same tool with **different** arguments many times, like `delivery_stats` for five regions? That is not a loop; it is work. The repeat rule only counts identical calls in a row, and the per-tool limit catches the rest.

**What if** a forbidden tool is asked for after the run is already stopped? Rule 1 comes first, so the reason stays the first one. The report should say why the run stopped, not the last thing that went wrong.
