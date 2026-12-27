# E08. A report without secrets

**Scenario.** Your report will be emailed and stored in inboxes. Any secret you captured while testing (a password, a token, an API key, a bearer header) must not travel in it (lesson 1). The last thing you do before a report leaves your hands is redact.

**Task.** Write `redact(text)` that returns the text with secrets replaced:

- `password: VALUE`, `password = VALUE`, and the same for `token`, `secret`, and `api_key` (case-insensitive, with `:` or `=` and any spaces around it), become `KEYWORD: [redacted]` keeping the keyword's original spelling case is not required — use lower-case `password: [redacted]` etc.
- `Authorization: Bearer XXXX` becomes `Authorization: Bearer [redacted]`.
- Leave everything else exactly as it is. Order and member numbers are not secrets.

**Hints.** Two `re.sub` calls. For the first, match `(password|token|secret|api_key)` then `\s*[:=]\s*` then the secret `\S+`, and replace with the keyword plus `: [redacted]`. For the bearer one, match `Bearer\s+\S+` and replace the value. Use `re.IGNORECASE`.

**What if** you redacted `password` but forgot `token`? A single live token left in a forwarded report is a door you opened and handed out. Redaction only helps if it is complete.

**This is a piece of the project.** The report is the product; this keeps it from becoming a leak.
