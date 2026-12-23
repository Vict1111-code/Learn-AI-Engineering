# E04. Branch names that tell a story
**Scenario.** Your team uses `type/short-description` branch names, such as `feat/login-retry` or `fix/cart-rounding`, so reviewers know the intent at a glance. Releases use `release/1.4.0`.

**Task.** Implement `validate_branch(name) -> tuple[bool, str]` returning `(True, "")` or `(False, reason)`.
- `main` and `develop` are always valid.
- Otherwise: `type/slug`, where type is one of `feat, fix, docs, chore, refactor, test, hotfix`; slug is lowercase letters, digits and single hyphens, 3 to 40 characters, no leading or trailing hyphen.
- `release/MAJOR.MINOR.PATCH` is valid for digits-only versions.
- Reasons must be non-empty strings that name the problem (they are shown to the developer).

**What if** you allow any name? `fix` and `Fix/My Branch!!` exist side by side and your CI scripts break on the spaces.
