# E06. Find and redact secrets before a tool result reaches the model

**Scenario.** Your company's internal MCP server has a `get_integration` tool that returns a partner's settings from the configuration store. The settings are nested JSON, and somewhere inside, depending on the partner, there is a `password`, an `api_key` or a token that someone pasted into a `notes` field. Everything in a tool result goes into the model's context, then into logs and traces, and maybe into an answer. You write the filter every result passes through: it finds secret values anywhere in the nested data, reports where they were, and replaces them before anything leaves the server.

Only the Python standard library is needed.

**Task.** In `solution.py`:

- `SECRET_KEYS = {"password", "secret", "token", "api_key", "apikey", "access_token", "private_key"}`.
- `PREFIXES = ("sk-", "ghp_", "xoxb-", "AKIA")`.
- `is_secret_key(key)`: `True` when the key, lowercased and with `-` replaced by `_`, is in `SECRET_KEYS` (so `"API-Key"` and `"Password"` count).
- `looks_like_secret(value)`: `True` when `value` is a string of at least 20 characters that starts with one of `PREFIXES`.
- `find_secrets(value)`: walk the value depth first (dict keys in their order, list items in order) and return the list of **paths** of secret values. A value is secret when its key passes `is_secret_key` (whatever the value's type, even a dict: do not look inside it), or when it is a string that `looks_like_secret`. A path starts with `$`; a dict key adds `.KEY`, a list index adds `[I]`. For example `$.partners[1].auth.password`. A secret string at the top is `$`.
- `redact(value)`: return a **new** value (do not change the input) where every secret value found by the same rules is replaced by the string `"[REDACTED]"`. Everything else stays as it was.

**Why this is a piece of the project.** The project's SECURITY.md asks what the model can read from your server. Orders carry customers' emails and addresses, and a real server's data often carries more than it should. A filter like this, with a test, is a cheap, provable answer to "can a secret end up in the model's context?".

**What if** you only checked the top-level keys? Secrets are rarely at the top. In real configuration files they sit three levels down, inside a list of environments, which is exactly where a quick look does not go.

**What if** someone stores a key under an innocent name, like `"notes": "sk-live-..."`? The key rule misses it, and the prefix rule catches it. Neither rule catches everything, which is why the best fix is at the source: a tool that does not need secrets should not be able to read them.

*Adapted from the 01 Edu subject [credentials_searches (DevOps Piscine, quest 6)](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/00-Piscines/piscine-devops/quest-06-python-data-and-files/credentials-searches), rewritten for this course.*
