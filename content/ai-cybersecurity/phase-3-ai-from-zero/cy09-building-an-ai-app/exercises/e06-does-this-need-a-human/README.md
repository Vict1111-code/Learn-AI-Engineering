# E06. Does this need a human?

**Scenario.** The model's output may trigger a tool, but the irreversible ones wait for a person (lesson 5). You write the policy that sorts a requested tool into auto, needs-a-human, or refuse.

**Task.** Write `decide(tool_name, allowed, risky)`.

- `allowed` is the set (or dict keys) of permitted tools; `risky` is the set of tools that always need a human.
- Return `"refuse"` if `tool_name` is not in `allowed`.
- Return `"needs_human"` if it is allowed **and** in `risky`.
- Return `"auto"` if it is allowed and not risky.

**Hints.** Check `allowed` first (an unknown tool is refused before anything else), then `risky`, then default to auto. Membership tests work the same on a set or on a dict's keys.

**What if** you checked `risky` before `allowed`? A tool not on the allow-list but listed as risky would return `"needs_human"`, offering a human the chance to run something that should never have been a tool at all. Refuse the unknown first.

**This is a piece of the project.** This decision gates every tool the model asks for.
