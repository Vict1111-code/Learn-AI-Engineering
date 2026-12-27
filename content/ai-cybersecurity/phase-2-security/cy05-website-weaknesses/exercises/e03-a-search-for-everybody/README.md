# E03. A search for everybody

**Scenario.** The reception writes: "The search has a problem with Mrs. O'Brien. We always type only *Brien*." You are the only person in the building who becomes nervous. You open the code, and find the function in the starter.

**Task.** Repair `search(db, words, order="day", page=1)`. The table exists:

```text
CREATE TABLE bookings (id INTEGER PRIMARY KEY, patient TEXT, day TEXT)
```

- It returns a list of `(id, patient, day)` for all bookings whose `patient` contains `words`. Capital or small letters do not matter (SQLite does this for a to z by itself). Spaces at both ends of `words` are ignored. Empty words find everything.
- **Every sign is an ordinary sign**: apostrophes, `%`, `_` and `\` too.
- `order` is one of these words. Everything unknown means `"day"`:
  - `"day"`: by day, and for the same day by id
  - `"patient"`: by name without looking at capital or small letters, and then by id
  - `"newest"`: the highest id first
- 10 results on each page. `page` arrives as whatever the visitor typed. Everything that is not a whole number from 1 upwards means page 1.

**First run the tests with the starter.** Look at which ones are red, and why. Then repair.

**Hints.** The two channels: `?` for the words, for the limit and for the offset. A dictionary for the order: the visitor chooses the key, and *you* write the SQL. `LIKE ? ESCAPE '\'`, as in the lesson. In Python, the SQL text then needs an `r` in front of it. `COLLATE NOCASE` sorts without looking at capital letters. For the page, a small helper function with `try` and `int(...)`. SQLite's numbers end at about 9 times 10 to the power of 18, so think about a visitor who types 30 digits.

**What if** you removed the apostrophe from `words`? Then Mrs. O'Brien can still not be found, and a report says "repaired".

**What if** `order` were checked with `if order in ("day", "patient")`, and *else* it were glued in anyway? This has happened. A check without a consequence is a comment.

**This is a piece of the project.** The booking site has exactly this search, and its sibling.
