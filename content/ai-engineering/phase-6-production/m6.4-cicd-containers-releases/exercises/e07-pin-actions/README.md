# E07. Are the actions pinned?

**Scenario.** A workflow step such as `uses: some-org/setup-tool@v2` runs someone else's code inside your pipeline, with your token and, in the deploy job, your cloud access. A tag like `v2` can be moved to new code at any time by whoever controls that repository; a full 40-character commit SHA cannot. In 2025 exactly this happened to a popular action: its tags were moved to a version that printed secrets into the build logs. Your team's rule (lesson 4) is: actions from GitHub itself (`actions/...` and `github/...`) may use a version tag; every other action must be pinned to a full commit SHA; nobody may point at a branch. You write the audit that CI runs on every workflow file.

Only the Python standard library is needed (`re`).

**Task.** In `solution.py`. The workflow is given as text; you do not need a YAML parser.

- `uses(text)`: a list of `(line_number, ref)` for every line whose content, after spaces and an optional `- `, starts with `uses:`. Line numbers start at 1. The ref is the text after `uses:`, without a trailing comment (`# ...`), surrounding spaces or quotes.
- `kind(version)`: `"sha"` if `version` is exactly 40 hexadecimal characters (lower case), `"tag"` if it matches `v?` followed by numbers separated by dots (`v4`, `4.1.7`, `v1.2`), otherwise `"branch"`.
- `problem(ref, trusted=("actions", "github"))`: the problem with one ref, or `None`:
  - a local action (starting with `./`) is fine;
  - a Docker action (`docker://...`) is fine only with a digest (`@sha256:` in it), else `"unpinned-docker"`;
  - no `@` at all: `"no-version"`;
  - a branch: `"branch"`;
  - a tag on an action whose owner (the part before the first `/`) is not in `trusted`: `"tag-on-third-party"`;
  - otherwise `None`.
- `audit(text, trusted=("actions", "github"))`: a list of `(line_number, ref, problem)` for the refs that have a problem, in line order.
- `has_default_permissions(text)`: `True` if the workflow has a `permissions:` line with no indentation (a default for all jobs).

**Why this is a piece of the project.** The project's release check asks for every action pinned to a full SHA and for read-only default permissions. This audit is how you would enforce the same rule in every repository of the team, not only in one.

**What if** you pin to a short SHA, like `@9f2c1d9`? A short SHA can be ambiguous, and an attacker can push a fork commit that starts with the same characters. Only the full 40 characters name exactly one commit. Keep the tag in a comment (`# v4.2.2`) so people can still read which version it is.

**What if** a pinned action has a security fix? Pinning does not mean never updating. Tools such as Dependabot open a pull request that moves the SHA, and that change goes through review and CI like any other.
