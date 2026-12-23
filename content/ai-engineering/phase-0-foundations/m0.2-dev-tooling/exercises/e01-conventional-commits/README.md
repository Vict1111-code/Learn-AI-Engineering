# E01. Commit messages a machine can read
**Scenario.** Your team wants release notes generated from commit messages. That only works if messages follow a format: `type(scope)!: description`, e.g. `feat(api): add retry`.

**Task.** Implement `parse_commit(msg)` returning a dict `{type, scope, breaking, description}` or raising `ValueError` if the first line does not match.
- Allowed types: `feat, fix, docs, style, refactor, test, chore, perf, ci, build`.
- `scope` is optional (`None` when absent). A `!` before the colon means `breaking=True`. A body line starting with `BREAKING CHANGE:` also sets `breaking=True`.
- The description must be non-empty after trimming and the colon must be followed by one space.

**What if** nobody enforces it? Your changelog becomes a pile of "fix stuff".
