# Project: A log reader that a clinic can use

## The real problem

Every server writes down who tried to log in. Almost nobody reads it. The file has thousands of lines, they all look the same, and the one that matters is on line 8,214. Attacks are often discovered weeks later, when the damage is done, and the warning was in the file all the time.

You are going to write a small program that reads the file in a second and says, in plain words, **where to look first**. It uses nothing except Python. Anyone who has a Linux server can run it.

## The situation

A week after your first check, **Mrs. Bello** writes again:

> We changed the passwords, as you said. But how do I know whether it helped? I cannot call you every morning. I need something that my nephew can run, for both branches, and that tells me if I must worry. And please: if he types something wrong, it must not fill the screen with strange English.

You get new logs from both branches. **Everything in them is made up.**

| File | What it is for |
| --- | --- |
| `main.log`, `north.log` | the two branches. They contain traps |
| `quiet.log` | a day when nothing happened |
| `big.log` | 120,000 lines, to see whether your program is fast enough |
| `empty.log`, `nologins.log` | files that must not confuse it |

## Where to build it

On real Linux, as in the first project: GitHub Codespaces, WSL or a virtual machine. Python 3 and Git are already there in a codespace. Make a folder `cy02-log-reader` in your solutions repo, download the two project files below into it, and run:

```bash
python3 make_logs.py
pip install pytest
```

If `pip` refuses with "externally managed environment", run `python3 -m venv .venv`, then `source .venv/bin/activate`, and then try again.

## What you build

```text
cy02-log-reader/
  make_logs.py          (given)
  self_check.py         (given)
  logreader.py          your program
  test_logreader.py     your tests
  findings.md           what the logs show, for Mrs. Bello
  README.md             how to use it, for her nephew
  self_check.txt        the output of self_check.py
  .gitignore            *.log   *.csv   .venv/   __pycache__/
```

### Part 1. The report

`python3 logreader.py main.log` prints this, with the right values:

```text
LOG REPORT: main.log
Lines read: 135
Other lines:
Failed logins:
Most tried account: name (times)
Busiest address was active for: 1 min 5 s

ADDRESS             FAILED  GOT IN  VERDICT
203.0.113.61            63  yes     ACT NOW
...
```

- **Other lines** are the lines that are not a complete login line: empty lines, half lines and other messages. Never hide what you could not read.
- **Most tried account**: the username with the most failures. If two are equal, the first in the alphabet.
- **Busiest address was active for**: the time from the first to the last *failure* of the address at the top of the table. This is the new piece. The time is the third word of a line. Turn it into seconds, subtract, and use your `duration` from E01. In these logs, the busiest address is always active within one day.
- **The table** has every address with at least one failure, the highest first. If two are equal, order them as text.
- **GOT IN** is `yes` only if a login succeeded *after* at least 5 failures from the same address, as in E08.
- **VERDICT** is `ACT NOW`, `WATCH` or `ok`, as in E02.
- If nobody failed, print the first four lines without *Most tried account*, and then `Nobody failed to log in.`

The words and the order must be as above. The spacing is yours, but make it a neat table.

### Part 2. It must not fall over

| When | Your program |
| --- | --- |
| no file name, or too many words | says how to use it |
| the file does not exist | says so, and repeats the name |
| the file is empty, or has no login lines | says so |
| there are damaged characters or half lines | continues, and counts them |

In the first three cases it stops with a **failure code**: `sys.exit("message")` does that. No traceback may ever reach Mrs. Bello's nephew. And each `except` must name the error it expects. Do not catch everything.

### Part 3. Save it

`python3 logreader.py main.log monday.csv` also writes the table to a CSV file, with the header `address,failed,got_in,verdict`. If that file already exists, the program says so and changes nothing.

### Part 4. Test it yourself

`test_logreader.py`, with at least 6 tests that you wrote. Include: a value exactly at the edge, a half line, the username trick from E06, and an empty input. Run them with `python3 -m pytest`. To test functions, your file needs this ending, so that importing it does not start the program:

```python
if __name__ == "__main__":
    main(sys.argv[1:])
```

### Part 5. `findings.md`: what do the logs say?

At most one page, to Mrs. Bello, for both branches:

1. **Did changing the passwords help?** Answer in the first sentence.
2. **What must happen today**, and who does it.
3. **What your program cannot see.** This is the most important part. Look at the logs with your own eyes. In `main.log`, somebody is attacking in a way that gets the verdict `ok` 26 times. In `north.log`, somebody got in and also got the verdict `ok`. And one person with the verdict `WATCH` is not an attacker at all. Find all three, explain each one, and say how you would improve the program.

### Part 6. Git

At least **8 commits**, made while you worked and not all at the end, with messages that say what changed. `self_check.py` puts the list into `self_check.txt`, and the auditor reads it.

## Before you submit

```bash
python3 self_check.py | tee self_check.txt
```

It says what is wrong without giving the answer. Commit, push, and give the platform a link to the folder.

## A plan for the work

| Hours | Do |
| --- | --- |
| 0.5 | Folder, logs, first commit. Read the first 60 lines of `main.log` yourself |
| 2 | Join your functions from E02, E04, E06 and E08. Print something, however ugly. Commit |
| 2 | The report as it should be, one line at a time. Commit after each |
| 1.5 | Everything that can go wrong. Commit |
| 1 | The CSV file. Commit |
| 1.5 | Your tests |
| 1.5 | `findings.md` and README |
| 1 | Self-check, read everything once more, submit |

## Out of scope

No web pages, no graphics, no downloaded packages except `pytest`. Do not connect to any address in the logs.
