# Project: Ward Notes, a private place for reminders

## The real problem

In very many clinics, the staff keep their reminders where it is easiest: in a WhatsApp group, or on a piece of paper at the desk. "Bed 4 is afraid of needles." "Call the daughter of Mr. Okoro after 6." The phone belongs to a person and not to the clinic. The group still contains people who left two years ago. The paper is read by everyone who waits at the desk.

They do not do this because they are careless. They do it because nobody gave them anything better that is just as easy. You are going to build it: a small website where each person has private notes, and where "private" is true.

## The situation

**Mrs. Bello** writes:

> The nurses need a place for their small notes. Everybody must see only their own. Really only their own: last year, somebody read a note about her own salary. I also want to be sure that if our computer is stolen, nobody has our passwords. My nephew will install it. He says that if it takes longer than ten minutes, he will not do it.

**Use only made-up names and made-up notes, now and always.** This is an exercise, not a medical product. Real notes about patients need more protection than one module can teach, and in most countries there are laws about them.

And one more thing. **You will come back to this site.** In the security phase, you review it and look for its weaknesses. What you build carefully now, you will not have to repair then.

## Where to build it

In a codespace, WSL or a virtual machine, as before. Make a folder `cy03-ward-notes` in your solutions repo, download `self_check.py` into it, and run:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install flask pytest
```

As soon as your `app.py` has a `create_app`, start the site with `flask run`. Flask finds the function by itself. Open the address that it prints. In a codespace, a button appears that opens it. **Leave the port "private"** in the *Ports* tab.

## What you build

```text
cy03-ward-notes/
  self_check.py         (given)
  app.py                your site, with create_app(database="notes.db")
  templates/            your pages
  test_app.py           your tests
  README.md             how to install and use it, for the nephew
  SECURITY.md           what it protects, and what it does not
  requirements.txt      flask
  self_check.txt        the output of self_check.py
  .gitignore            *.db   .venv/   __pycache__/   .env
```

### Part 1. The pages

The addresses and the field names must be exactly these, because the self-check and the auditor use them.

| Request | Fields | Answer |
| --- | --- | --- |
| `GET /signup`, `GET /login` | | a form |
| `POST /signup` | `name`, `password` | creates the account, then redirects to `/login`. A problem: status 400, and the form with an explanation |
| `POST /login` | `name`, `password` | redirects to `/`. Wrong: 401 and `Wrong name or password.` |
| `POST /logout` | | redirects to `/login` |
| `GET /` | | your name, a form for a new note, and your notes, the newest first. Each has a link to `/notes/<id>/edit` and a button to delete it |
| `POST /notes` | `text` | saves a note, then redirects to `/` |
| `GET /notes/<id>/edit` | | the form with the note |
| `POST /notes/<id>/edit` | `text` | changes the note, then redirects to `/` |
| `POST /notes/<id>/delete` | | removes the note, then redirects to `/` |

- Names and passwords follow the rules from E06. A note has 1 to 2,000 characters after spaces at both ends are removed. Otherwise: 400, and the text stays in the form.
- Without a login, every page except `/signup` and `/login` redirects to `/login`.

You have built almost all of it already: the forms in E04, the notes in E05, the accounts in E06, the door in E07, and the rule about other people's notes in E08. The project is to make *one* thing out of five.

### Part 2. The promises

| Promise | How |
| --- | --- |
| Only your own notes | the owner is part of every SQL question. Somebody else's note answers 404, exactly like a note that does not exist |
| A stolen database gives no passwords | only salted, slow hashes |
| Text is only text | parameters for SQL, templates for pages. Never `safe` |
| Nobody can forge a login | the key comes from `NOTES_SECRET`, or is new and random at each start. It is never in the code |
| No surprise by link | everything that changes something needs POST. The cookie is `HttpOnly` and `SameSite=Lax` |
| The next person at a shared computer sees nothing | see below |

**The last one is new.** Sign in, write a note, sign out, and press the browser's *Back* button. On many computers, the note is there again: the browser kept a copy of the page. In a clinic, three people share one computer. A header tells the browser to keep nothing: `Cache-Control: no-store`. You need to put it on **every** answer, in one place. Look for `after_request` in Flask's documentation. It is a function that receives every answer before it leaves:

```python
@app.after_request
def before_it_leaves(answer):
    ...
    return answer
```

### Part 3. Your tests

`test_app.py`, with at least **10 tests** that you wrote. At least three of them are attacks, and one of these is: *user B asks for the note of user A*. Give each test its own empty database. pytest has a fixture named `tmp_path` that gives you a new, empty folder for each test:

```python
@pytest.fixture
def app(tmp_path):
    return create_app(str(tmp_path / "test.db"))
```

**Prove that your tests can fail.** Remove `AND owner = ?` from one question, run the tests, and see red. Put it back. If nothing became red, you have a decoration and not a test. Write in `SECURITY.md` what you removed, and which test noticed.

### Part 4. `README.md`, for the nephew

From nothing to a running site in **under ten minutes**. Commands that can be copied, in the right order, and what he should see after each. How to stop it, and how to start it again tomorrow *without everybody being signed out*. (Think about the key.) How to make a backup of the notes, and where the backup must not be.

**Test it:** delete the folder, clone your repo again, and do exactly what your README says, nothing else. Better: give it to a friend, and stay silent.

### Part 5. `SECURITY.md`: what it protects, and what it does not

At most one page, for Mrs. Bello, in plain words:

1. What the site protects, and how you know. Name the test.
2. The proof from Part 3.
3. **What it does not protect.** This is the most important part. There are at least five honest answers. Some questions to find them: What if somebody tries a thousand passwords? What if the computer itself is stolen: are the *notes* safe? Who else can read the database? What happens when a nurse forgets her password? What would have to change before this could be used by three branches over the internet?
4. Would you let her use it for real notes about patients, today? Give a clear answer, and the reason.

### Part 6. Git

At least **10 commits** while you work. The database never goes into Git, not even once.

## Before you submit

```bash
python3 self_check.py | tee self_check.txt
```

It uses your site like a normal person, and then attacks it like a bad one. It says what is wrong, and not how to repair it. Commit, push, and give the platform a link to the folder.

## A plan for the work

| Hours | Do |
| --- | --- |
| 1 | Folder, `create_app`, the tables, an empty home page that runs. Commit |
| 2 | Sign-up, login and logout, with E06 and E07. Commit |
| 2.5 | Notes: list, add, change, delete, with E04 and E05. Commit after each |
| 1.5 | Run the self-check for the first time. Repair, one line at a time |
| 2 | Your tests, and the proof that they can fail |
| 1 | README, tested in a new folder |
| 1.5 | `SECURITY.md` |
| 0.5 | Read everything once more, submit |

## Out of scope

No JavaScript, no design beyond clean HTML, no email, no "forgot password". **Do not put this site on the internet**, not even to show it to a friend. A codespace with a private port is the right place.
