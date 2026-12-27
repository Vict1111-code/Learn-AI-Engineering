# E03. Redaction: logs you can share

**Scenario.** Your traces hold what customers typed, and customers type their emails and phone numbers. Before traces go to a vendor's dashboard or into a bug report, you redact them. Too little and you leak personal data; too much and you destroy the order ids the vendor needs to investigate.

Only the Python standard library is needed (`re`).

**Task.** In `solution.py`.

- `redact(text)`: replace every email address with `[EMAIL]` and every phone number with `[PHONE]`, and return `(new_text, count)`, where `count` is the number of replacements. Do emails first.
  - An email is one or more of letters, digits, `.`, `_`, `%`, `+` or `-`, then `@`, then a domain with at least one dot (such as `mail.example.org`).
  - A phone number starts with an optional `+` or `(` (or both, in that order), then a digit, and runs over digits, spaces, `-`, `(` and `)` to end on a digit, with at least 10 digits in total. Examples: `+234 803 555 0142`, `08035550142`, `0703-555-0142`, `(0809) 555 0142`.
  - Order ids such as `K-48213` and short numbers such as `2 kettles` or `7 to 10 days` must survive.
- `redact_record(record)`: return a copy of a nested structure of dicts, lists, strings and other values, with every string redacted and everything else unchanged.
- `leaks(records)`: the number of records (dicts) in a list that still contain an email or a phone number in any string, at any depth.

**What if** you redacted with one broad rule such as "remove any run of 5 or more digits"? Order ids, amounts and timestamps vanish, and the vendor cannot match a single complaint to an order.
