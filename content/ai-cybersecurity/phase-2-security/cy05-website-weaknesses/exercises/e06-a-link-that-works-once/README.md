# E06. A link that works once

**Scenario.** In the old booking site, the link for a forgotten password contains the name of the user, slightly mixed up. It works for ever. You find this out, and look at the clock. It is Friday, 16:30. You stay.

**Task.** Two tables exist:

```text
CREATE TABLE users  (name TEXT PRIMARY KEY, password_hash TEXT NOT NULL, version INTEGER NOT NULL)
CREATE TABLE resets (name TEXT PRIMARY KEY, token_hash TEXT NOT NULL, ends INTEGER NOT NULL)
```

`now` is always the time in whole seconds. Write two functions:

1. `start(db, name, now)` returns a new secret token (as text) for the link, or `None` if there is no such user.
   - At least 32 random bytes, from `secrets`.
   - The database contains only the SHA-256 of it.
   - It is valid for 30 minutes: until `now + 1800`, including this second.
   - A new link makes the older one of the same person invalid.
2. `finish(db, token, new_password, now)` returns `True` if the password was changed, and `False` if the token is unknown, over, or used.
   - If the token is good, but the password has fewer than 15 characters, raise a `ValueError`. **The token stays valid**: the person can try again.
   - The token works only once.
   - Store the password with `generate_password_hash`.
   - Increase `version` by 1. (The site keeps this number in the session, and signs out everybody whose number is old.)
   - Everything is saved, or nothing.

Whatever stands in the link, `finish` does not crash.

**Hints.** `with db:` saves everything together, or nothing. `INSERT OR REPLACE INTO resets ...` replaces the older line, because `name` is the key. To check and to use up the token in *one* step, so that two clicks in the same second cannot both win: `DELETE FROM resets WHERE token_hash = ? AND ends >= ?`, and look at `rowcount`. Get the name before. A token from an address can contain strange letters: `token.encode(errors="replace")`.

**The page around it** always says the same sentence, for known and unknown names: *"If this account exists, we have sent a link."* Your function returns `None`, and the page keeps the secret.

**What if** you stored the token itself? Whoever gets a copy of the database on Friday evening uses all open links before Monday.

**What if** you forgot `version`? The owner changes her password, because somebody is in her account. And he stays in it.

**This is a piece of the project.** Copy both functions into the booking site.
