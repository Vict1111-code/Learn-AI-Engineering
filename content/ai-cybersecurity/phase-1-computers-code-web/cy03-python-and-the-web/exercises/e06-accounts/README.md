# E06. Accounts that can be stolen without harm

**Scenario.** Assume that one day somebody copies the clinic's database. It happens to large companies with whole security teams. Your job is to make sure that the thief learns nothing useful from the accounts table.

**Task.** The table exists:

```text
CREATE TABLE users (name TEXT PRIMARY KEY, password_hash TEXT NOT NULL)
```

Write two functions:

1. `sign_up(db, name, password)` creates an account and returns `None` if everything went well. Otherwise it returns a text that explains the first problem, in this order:
   - the name is not 3 to 20 characters long, or contains anything other than small letters `a` to `z` and digits: `"Choose a name of 3 to 20 small letters and digits."`
   - the password is shorter than 15 characters: `"Use at least 15 characters. A short sentence is easy to remember."`
   - the name is already taken: `"That name is taken."`
2. `password_ok(db, name, password)` returns `True` or `False`. For an unknown name it returns `False`, and **still checks a password hash**, so that it takes just as long.

Store only a hash, made with `generate_password_hash` from `werkzeug.security`.

**Hints.** For the name, check every character: `all(c in "abc...0123456789" for c in name)`. `string.ascii_lowercase` and `string.digits` save typing. For a name that is taken, *try* to insert, and catch `sqlite3.IntegrityError`. The database knows better than you. For the unknown name, make one hash when the program starts, for a password that nobody has.

Password hashing is slow on purpose, so the tests take a few seconds.

**What if** you first asked "is the name free?" and then inserted it? Two people who sign up with the same name in the same second both hear "yes". The second one gets an error page, or worse. `PRIMARY KEY` keeps the promise for you.

**What if** you answer "That name is taken"? Then a stranger can find out who has an account. For a sign-up with freely chosen names, you can hardly avoid it. For the *login*, you can. That is why `password_ok` only ever says `False`.

**This is a piece of the project.** Copy both functions into it.
