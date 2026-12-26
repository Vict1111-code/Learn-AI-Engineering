# E03. One password, many doors

**Scenario.** Account lockout is on, and yet staff are being locked out in droves. The cause is password spraying: one common password tried once against many usernames, so no single account trips the lockout (lesson 3). You catch it by looking at the *source*, not the account.

**Task.** Write `sprayers(fails, min_users=5)`.

- `fails` is a list of `(source, username)` rows, one per failed login.
- For each source, count the number of **distinct** usernames it failed against.
- Return the sorted list of sources that failed against at least `min_users` distinct usernames.

**Hints.** A `dict` of `source -> set(usernames)` gives you distinct users for free. Count the size of each set, not the number of rows.

**What if** you counted failed attempts instead of distinct usernames? One source hammering a single account (brute force, many attempts, one user) would be flagged as a spray, and a real spray (one attempt against each of many users) would be missed.

**This is a piece of the project.** The spray detector and the brute-force detector count different things; this one teaches which.
