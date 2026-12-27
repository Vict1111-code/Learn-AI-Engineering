# E04. The same door, from everywhere at once

**Scenario.** An attacker with a list of leaked passwords signs in to the accounts that reused them (credential stuffing, lesson 3). One tell is **impossible travel**: the same account signing in from two far-apart places within minutes, which a real person cannot do.

**Task.** Write `impossible_travel(events, window=60)`.

- `events` is a list of `(username, minute, place)` rows. `minute` is an integer number of minutes (so you need no clock or time zone). `place` is a short label like `"NG"` or `"US"`.
- For each user, look at their logins in time order. Flag the user if two **consecutive** logins are from **different** places **and** less than `window` minutes apart.
- Return the sorted list of flagged usernames, each once.

**Hints.** Group events by user, sort each user's events by minute, then walk neighbouring pairs. "Less than `window`" means `gap < window`, strictly.

**What if** you flagged any user who ever logged in from two places? Someone who logs in from home in the morning and from another country next week would be flagged, though that is an ordinary trip. It is the *speed* that is impossible, so the time gap is the point.

**This is a piece of the project.** Stuffing and travel are how a correct-but-stolen password still gives itself away.
