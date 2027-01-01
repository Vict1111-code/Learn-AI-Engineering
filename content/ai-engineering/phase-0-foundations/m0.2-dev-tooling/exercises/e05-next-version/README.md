# E05. The next version number, from the commits

**Scenario.** Your team publishes a small package that three other teams use. They read the version number to decide whether an upgrade is safe: `2.4.1` to `2.4.2` should be a bug fix, `2.5.0` new features, `3.0.0` "something you use has changed, read the notes". Nobody wants to choose the number by feeling on release day, so the release script reads the commit messages since the last tag (the Conventional Commits of exercise 1) and decides.

**Task.** In `solution.py` write two functions.

1. `parse_version(text) -> tuple[int, int, int]` reads `MAJOR.MINOR.PATCH`, with an optional `v` in front (`v1.4.0`). Each part is a whole number without a leading zero (but `0` itself is fine). Anything else (`1.4`, `1.04.0`, `1.4.0-beta`, spaces inside) raises `ValueError`.
2. `next_version(current, messages) -> str`. `messages` is a list of full commit messages (first line, then maybe a body).
   - A breaking change (a `!` before the colon, or a body line that starts with `BREAKING CHANGE:`) makes a **major** bump: `2.4.1` becomes `3.0.0`.
   - Otherwise any `feat` makes a **minor** bump: `2.5.0`.
   - Otherwise any `fix` or `perf` makes a **patch** bump: `2.4.2`.
   - Other types (`docs`, `chore`, `test`, ...) and messages that do not follow the format do not change the version. If nothing changes it, return `current` unchanged.
   - Keep the `v` if `current` had one. Only one bump happens, however many commits there are.

**Why this is a piece of the project.** The project asks for at least five Conventional Commits. With this function, those commits are not only tidy: they decide the version of your template, and the release notes can say why.

**What if** ten `fix` commits land in one release? Still one patch bump: `2.4.1` to `2.4.2`, not `2.4.11`. A version says what kind of change happened, not how many commits it took.

**What if** the package is still at `0.x`? By the Semantic Versioning rules, anything may change before `1.0.0`, and many teams bump only the minor number for breaking changes then. This exercise keeps one rule for every version, so write down in your README which rule your team uses.
