# E08. An audit record

**Scenario.** An app you cannot see into is one you cannot defend (lesson 6). For every tool call you build one record, with any secret in the arguments redacted before it is stored.

**Task.** Write `audit(user, tool, args, decision, outcome)`.

- Return a dict `{"user": user, "tool": tool, "args": safe_args, "decision": decision, "outcome": outcome}`.
- `safe_args` is `args` with secrets redacted: in each value (treat values as strings), replace a `token`, `password`, `api_key` or `secret` assignment with the keyword plus `: [redacted]`.
- Specifically, a case-insensitive match of `(token|password|api_key|secret)` followed by optional spaces, then `:` or `=`, then non-space characters, becomes `<keyword>: [redacted]` (keyword lower-cased).
- Leave everything else unchanged.

**Hints.** `import re`. Build one pattern `r"(?i)\b(token|password|api_key|secret)\b\s*[:=]\s*\S+"` and `re.sub` it to `lambda m: f"{m.group(1).lower()}: [redacted]"` over `str(value)` for each arg.

**What if** you logged the raw arguments? The investigation that reads these logs would spread any secret the call carried into a dashboard several people can see. What you do not store cannot leak.

**This is a piece of the project.** Every tool call your app makes produces one of these.
