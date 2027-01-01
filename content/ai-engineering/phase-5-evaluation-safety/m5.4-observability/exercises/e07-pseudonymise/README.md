# E07. Pseudonyms and card numbers: logs you can still debug

**Scenario.** E03 replaced emails and phone numbers with `[EMAIL]` and `[PHONE]`. Two problems remain. First, support engineers need to follow one customer across many traces ("did the same person get three wrong answers?"), which a blank `[USER]` destroys. Second, customers paste card numbers into the chat when a payment fails. You replace user ids with a **keyed pseudonym** (the same customer always gets the same token, and nobody without the key can turn it back), and you mask card numbers, but only real ones: a long order or tracking number must stay, because the vendor needs it.

Only the Python standard library is needed (`hmac`, `hashlib`, `re`). The card numbers in the tests are the well-known test numbers that payment providers publish; no real card is used.

**Task.** In `solution.py`.

- `pseudonym(value, key)`: `"u_"` followed by the first 10 hex characters of `hmac.new(key.encode(), str(value).encode(), hashlib.sha256).hexdigest()`.
- `luhn_ok(digits)`: the Luhn check on a string of digits: from the right, double every second digit, subtract 9 from any result above 9, add everything; valid if the sum ends in 0. `False` for anything that is not only digits.
- `mask_cards(text)`: find runs of 13 to 19 digits where single spaces or dashes may separate the digits, and which are not directly next to another digit or dash. Replace each run whose digits pass `luhn_ok` with `[CARD ****dddd]`, the last four digits. Leave other runs alone. Return `(new_text, count)`.
- `scrub_record(record, key)`: a **new** dict without the keys `"email"` and `"phone"`, with `"user_id"` replaced by its pseudonym, `"text"` passed through `mask_cards`, and every other field unchanged. Do not change the input.

**Why this is a piece of the project.** The project's export must be safe to share with a vendor and still useful. Pseudonymous user ids let the vendor group traces by customer; masked cards keep payment data out of their systems.

**What if** you used a plain SHA-256 of the user id without a key? Anyone with a list of ids could hash them all and match the tokens back. The key, kept out of the logs and changed on a schedule, is what makes it a pseudonym.

**What if** a customer writes the card number with dots, or as two lines? This pattern misses it. Redaction is a net with holes: keep content capture off where you can, and limit who can read what is captured (lesson 3).
