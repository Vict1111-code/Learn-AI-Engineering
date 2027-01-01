# E07. Spotting the lethal trifecta in an agent's tools

**Scenario.** Kora Home's teams keep adding tools to their agents: one reads orders, one reads the customer's ticket, one browses the web, one sends email. Each tool looks harmless on its own. Lesson 2's **lethal trifecta** is the combination to avoid: access to **private data**, exposure to **untrusted input** that can carry instructions, and a way to **communicate outside**. An agent with all three can be talked into sending private data to a stranger. You write the check that runs in code review on every agent configuration, and on the tools each live session actually used, and that suggests which single tool to take away.

Only the Python standard library is needed.

**Task.** In `solution.py`. `tools` maps a tool name to a set of capabilities, drawn from `LEGS = ("private_data", "untrusted_input", "external_comms")`. A tool may have none, one or several.

- `capabilities(tool_names, tools)`: the union of the capabilities of the named tools, as a set. Raise `ValueError` for a name not in `tools`.
- `missing_legs(tool_names, tools)`: the legs the named tools do not give, in the order of `LEGS`.
- `has_trifecta(tool_names, tools)`: `True` if no leg is missing.
- `breaking_removals(tool_names, tools)`: if the tools have the trifecta, the sorted names (duplicates removed) of the tools whose removal alone leaves a leg missing; `[]` if there is no trifecta, or if no single removal breaks it.
- `risky_sessions(sessions, tools)`: `sessions` maps a session id to the list of tools it used. Return the sorted ids of the sessions whose tools have the trifecta.

**Why this is a piece of the project.** The project's agent reads tickets (untrusted), looks up customers (private) and can send email (outside). Its threat model must name this combination, and its defences must break it, or gate its outside leg behind code that checks where data goes.

**What if** no single removal breaks the trifecta? Two tools give the same leg, as `crm_notes` and `read_orders` both give private data. Then removing one is not enough; split the agent into two, or put the outside leg behind an allow-list and a human approval.

**What if** the check passes because a tool's capabilities were listed wrongly? A "search FAQ" tool that can also fetch any URL is a way out. The check is only as honest as the capability list, so review that list like code.
