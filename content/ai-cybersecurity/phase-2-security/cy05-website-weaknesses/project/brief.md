# Project: The site that nobody knows any more

## The real problem

Most code in the world was written by somebody who has left. A small company made a site for a clinic, a school or a shop. The company closed, the site is still running, and it holds the data of real people. Everybody says: "But it works!"

Somebody must read it, say honestly what is wrong, and repair it **without breaking the daily work**. This is called a *secure code review*. Companies pay for it, and very often the person who can do it is hard to find.

## The situation

**Mrs. Bello** writes:

> We bought a booking site three years ago. It does everything that we need. The company does not answer the phone any more, and I believe that it does not exist.
>
> On Saturday, three bookings disappeared. Mr. Okoro has the insurance card of a young woman. And reception says that Mrs. O'Brien cannot be found.
>
> Can you look inside? I must know whether we can keep it. The nurses are used to it, so please do not make a new one.

You already know some of these stories from the exercises. Now they are all in one file, together with others that nobody has noticed.

## Where to build it

In a codespace, WSL or a virtual machine. Make a folder `cy05-booking-review` in your solutions repo, and download the four project files into it.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install flask pytest
pip freeze | grep -i -E "^(flask|pytest)=" > requirements.txt
printf "*.db\nuploads/\n.venv/\n__pycache__/\n" > .gitignore
python3 -m pytest -q test_works.py      # red: there is no app.py yet
cp original.py app.py
python3 -m pytest -q test_works.py      # green: the old site works
```

**`original.py` is weak on purpose.** Start it only on your own computer, only with the made-up people in it, and never on an address that others can reach. All people in it are invented. Their password is `four tired goats sing`.

## What you build

```text
cy05-booking-review/
  RULES.md  original.py  test_works.py  self_check.py     (given, never changed)
  REVIEW.md            1. the map, and how you read
  findings.json        2. what you found, the worst first
  test_security.py     3. one test for each finding
  app.py               4. the repaired site
  report.md            5. one page for Mrs. Bello
  requirements.txt  .gitignore  self_check.txt
```

### Part 1. The map, before any repair

Read `RULES.md` first, and twice. A review without rules is only an opinion. Then make the map in `REVIEW.md`: a table with **every** door of `original.py`. Write the addresses exactly as in the code, for example `/bookings/<int:number>`.

For each door: who *may* use it (from the rules), who *can* use it (from the code), and what it changes. Your list from E01 helps. Where the two columns are different, you have a finding, before you have looked for a single one.

Then read three times, each time with another question:

1. **Rule by rule:** in which line is this rule kept? If you find no line, it is not kept.
2. **From the sinks backwards:** every `execute`, `safe`, `href`, `redirect`, `save` and `send_file`. Where does the value come from?
3. **What is not there?** A missing check has no line that you can find.

Your first reader from E02 can go before you. It finds some of the weaknesses. Note which ones it did *not* find. That is an interesting part of `REVIEW.md`.

At the end, `REVIEW.md` also says what you did **not** look at.

### Part 2. The findings

`findings.json` is a list, the worst first:

```text
[
  {"title": "Nurses can delete bookings",
   "rule": 1,
   "risk": "medium",
   "where": "delete()",
   "source": "number in the address",
   "sink": "DELETE",
   "means": "What this means for the clinic, in one sentence that Mrs. Bello understands",
   "why": "Why this risk and not another one",
   "repair": "What you changed",
   "siblings": "Where else you searched for the same mistake, and what you found",
   "test": "test_a_nurse_cannot_delete"},
  ...
]
```

- **At least 12 findings**, for at least 9 of the 10 rules. There are more than 20 in the site.
- `risk` is `high`, `medium` or `low`. Use likelihood and impact, as in Module 4.
- `siblings` is never empty. "I read all eight functions that change something, and only this one ..." is a good answer.
- **Describe the weakness, not an attack.** Where it is, what it means and how it is repaired is what an owner needs. A recipe helps only the wrong people, if the report is lost.

### Part 3. A test first, then the repair

For each finding:

1. Write a test in `test_security.py` that says what *should* be. It must be **red** for the old site.
2. Repair `app.py`. The test becomes green.
3. Run `test_works.py`. It must still be green.
4. Commit, with a sentence that says what is safe now.

```bash
BOOKING_APP=original python3 -m pytest -q test_security.py     # red
python3 -m pytest -q test_security.py test_works.py            # green
```

Begin your tests like this:

```text
import importlib, os
import pytest
from test_works import PASSWORD, PNG, post, sign_in

@pytest.fixture
def app(tmp_path):
    module = importlib.import_module(os.environ.get("BOOKING_APP", "app"))
    return module.create_app(str(tmp_path / "t.db"), str(tmp_path / "uploads"))
```

`post` fills in a form as a person does, also when your forms have a hidden field. To test an answer 500, set `app.config["PROPAGATE_EXCEPTIONS"] = False` first.

Harmless marks are enough in every test: a name with an apostrophe, `<i>hello</i>`, the booking of the other house, a file that is not a picture. You prove that a door is open by opening it, and not by carrying something out.

### Part 4. The repaired site

`app.py` keeps all ten rules. Some things are fixed, because the clinic and the self-check need them:

- `create_app(database, uploads, clock=time.time)` stays, and all addresses and field names stay. Ask `clock()` for the time, so that a test does not have to wait for 30 minutes.
- Read `BOOKING_SECRET` inside `create_app`, so that each start gets its own key.
- `app.mails` stays: a list of `(name, link)`, and the link ends with `/reset?token=...`. It takes the place of real emails.
- `sort` has the values `day` and `patient`. The hidden field is called `csrf`.
- You may add tables and columns. The database of the clinic starts empty again, so no old data must be moved.

**Repair the cause, and not the example.** If you repair the search so that `O'Brien` works, and then find the same mistake twice more, you have learned the most important habit of this project. One check that runs before *every* request is better than thirteen checks that somebody must remember.

Do not write everything new. The nurses know this site, and a new program has new mistakes. The difference between `original.py` and `app.py` should be easy to read:

```bash
diff -u original.py app.py | less
```

### Part 5. One page for Mrs. Bello

`report.md`, 150 to 450 words, without a single technical word:

- Can the clinic use the old site? And the new one? The answer is the first sentence.
- The three worst things, as they would happen in the clinic.
- What *she* must do or answer. One question is very important: **who could reach the old site during the last three years?** Say why you ask.
- What will be different for the nurses.
- What you did not look at.

You may explain what probably happened on Saturday. Separate what you *know* from what you *think*. You have only the code. You have no log.

### Part 6. Git

At least 12 commits while you work. One finding for each commit is a good rhythm. No database, no uploaded files, no secret key.

## Before you submit

```bash
python3 self_check.py | tee self_check.txt
```

It needs about half a minute. It says *which rule* is still broken, not where. To see how the old site does, try `BOOKING_APP=original python3 self_check.py`.

**Do Parts 1 and 2 before you run it.** With the list of the self-check in front of you, you will find what it names, and nothing else. Without it, you learn to find things that nobody has named. In your next review, there will be no self-check.

Commit, push, and give the platform a link to the folder.

## A plan for the work

| Hours | Do |
| --- | --- |
| 1 | Read the rules. Start the old site and use it as a nurse, then as a manager |
| 1.5 | The map |
| 2.5 | Three readings, first list of findings with their risks |
| 5 | Test, repair, siblings, commit. The worst first |
| 1 | Self-check. What did you miss, and why? Write it into `REVIEW.md` |
| 1 | The page for Mrs. Bello, read aloud. Submit |

## Out of scope

No tools that attack automatically, and no other site than this one on your own computer. If you want to practise the other side, use the laboratories that are linked in the lessons. They are made for it, and they are legal.
