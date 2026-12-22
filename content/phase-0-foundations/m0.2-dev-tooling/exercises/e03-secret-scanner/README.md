# E03. Catch a leaked key before it ships
**Scenario.** A teammate pastes a real API key into a config file and commits it. Public repositories are scanned by bots within minutes. A pre-commit check can stop this.

**Task.** Implement `scan_text(text) -> list[dict]` returning findings `{line, kind}` (1-based line numbers) for:
- `aws_access_key`: `AKIA` followed by 16 uppercase letters or digits.
- `private_key`: a line containing `-----BEGIN` and `PRIVATE KEY-----`.
- `generic_secret`: an assignment like `api_key = "..."`, `secret: '...'`, `token="..."`, `password = "..."` (key name contains `key`, `secret`, `token` or `password`, case-insensitive) whose quoted value is at least 12 characters and does not look like a placeholder (contains `example`, `changeme`, `your_`, `xxxx` or `<`, case-insensitive).

Never include the secret value itself in a finding.

Use only obviously fake keys in tests. Real keys never belong in tests, docs or chats.

**What if** the scanner prints the key it found? Now your CI logs contain the secret too.
