# E02. Read a .env file safely
**Scenario.** Apps keep configuration in `.env` files (`KEY=value`). A hand-rolled parser that mishandles quotes or comments leaks the wrong value into production.

**Task.** Implement `parse_env(text) -> dict[str, str]`:
- Ignore blank lines and lines starting with `#`.
- Split on the first `=` only. Trim whitespace around key and value.
- A value wrapped in matching single or double quotes has the quotes removed (quoted values may contain `#` and `=`). An unquoted value stops at ` #` (space then hash), which starts an inline comment.
- Optional `export ` prefix on the key is allowed and removed.
- A non-blank, non-comment line with no `=` or an empty key raises `ValueError`.
- Later duplicates override earlier ones.

**What if** you committed your `.env`? A leaked API key can be abused within minutes by bots that scan public repos. Keep `.env` in `.gitignore` and commit `.env.example` instead.
