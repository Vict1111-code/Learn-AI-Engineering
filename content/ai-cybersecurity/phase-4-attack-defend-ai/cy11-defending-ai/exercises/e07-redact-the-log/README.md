# E07. Redact the log

**Scenario.** AI-app logs are full of user text and may carry secrets (lesson 6). You redact before storing, so the log is safe to keep and share with responders, while the request id and the action stay for investigation.

**Task.** Using `re`, write `redact(line)` that replaces, in this order:

- an API key `sk-` followed by 8 or more letters/digits, with `[KEY]`;
- a run of 13 to 16 digits (a card-like number), with `[CARD]`;
- an email address, with `[EMAIL]`.

Return the redacted string.

**Hints.** Three `re.sub` calls. Key: `r"sk-[A-Za-z0-9]{8,}"`. Card: `r"\b\d{13,16}\b"`. Email: `r"[\w.+-]+@[\w-]+\.[\w.-]+"`. Apply them in the order given.

**What if** you redacted only the email? The key and card number would sit in your log, so a leaked log is a second breach. Redact every secret shape.

**This is a piece of the project.** Your monitoring plan logs through this redactor.
