# Project: The computer in the corner

## The real problem

In almost every small organisation, there is a computer in a corner. It has been running for years. Somebody installed it who does not work there any more. Everybody needs it every day, and nobody dares to touch it.

It is not attacked because it is important. It is attacked because it is *there*, and because programs try all doors of the world, every night. Hospitals, schools and town halls have stood still for weeks because of a computer like this one.

To look at such a computer calmly, to say what is wrong **in the right order**, and to repair it **so that the work goes on**: this is what a good administrator does. After this week, you have done it once.

## The situation

**Mrs. Bello** writes:

> The site is safe now, you say. Good. But where does it *live*? In the room with the mops, there is a computer. HostCo installed it in August 2024. In February 2025 we stopped working with them. Since then, my nephew Sani presses the button when something hangs.
>
> I have asked him to run your little script. He sent me this text. I understand only the name of the computer.
>
> Please tell me what is wrong with it, what you do first, and what *I* have to do. And please: the nurses must be able to work on Tuesday.

## Where to build it

In a codespace, WSL or a virtual machine with Ubuntu. Make a folder `cy06-server-audit` in your solutions repo, and download the project files into it.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pytest
printf "own*.txt\nown*.json\n*.db\n.venv/\n__pycache__/\n" > .gitignore
```

**The clinic, its people and all weaknesses in the files are made up.** You examine two computers: the invented one, as a text, and your own.

## What you build

```text
cy06-server-audit/
  RULES.md  rules.json  advisories.json  server.txt      (given)
  collect.sh  self_check.py                              (given)
  audit.py   test_audit.py       1. the program that compares a computer with the rules
  accepted.json  plan.json       2. what you do, in which order, with a way back
  repaired.txt                   3. the computer as it should be
  own.md                         4. your own computer
  restore.txt                    5. a copy that you have really tried
  report.md                      6. one page for Mrs. Bello
  .gitignore  self_check.txt
```

### Part 1. The program

Read `RULES.md` and `server.txt` first, with a pencil and without a program. What do *you* see? Write it down. It will be interesting later.

Then write `audit.py`, with the function

```text
audit(text, rules, advisories)  ->  [{"rule": "open-service", "thing": "21/tcp", "due": "2027-01-20"}, ...]
```

`text` is the content of the snapshot. `rules` and `advisories` are the loaded JSON files. The rules, the exact words for `thing`, and the order are in `RULES.md`. Your exercises are the parts:

| Part of the snapshot | Exercise |
| --- | --- |
| `packages` | E02 and E03 |
| `listening` | the example in lesson 3 |
| `sshd` | E04 |
| `passwd`, `group`, `password_status` | E05 |
| `files`, `root_runs` | E06 |
| `sudoers` | E07 |
| `backups` | E08 |

And the command `python3 audit.py server.txt rules.json advisories.json` prints a list for people, for example:

```text
AUDIT of hope-server, 2027-01-18 20:00
12 findings, 1 of them late

DUE             RULE           THING
2027-01-13 late old-software   apache2
...
```

- Exit code 0: nothing found. 1: something found. 2: **the check was not possible**, with a clear sentence on `stderr` and without a traceback.
- A missing part of the snapshot is code 2. The most dangerous audit program in the world is one that says "all is well" because it could not read a file.
- Names of files come from strangers. Signs that cannot be printed do not reach the terminal.
- `test_audit.py`: at least 10 tests of your own. A good one changes one line in the snapshot, and expects one finding more or less.

### Part 2. The plan

First, think about the list and not about the single lines. **At least one of these findings is not a weakness. It is a trace.** Which one? What do you know, and what do you only believe? What does it change for *all other* findings? And what must you therefore *not* do first?

`plan.json` is a list of steps, in the order in which you do them:

```text
[{"when": "2027-01-19T08:00",
  "closes": [["open-service", "21/tcp"], ["open-service", "8081/tcp"]],
  "do": "what you do, so exactly that Sani could do it",
  "test": "how you see that the clinic can still work, and that the hole is closed",
  "back": "what you do if the test fails"}, ...]
```

- Every finding is in a step, or in `accepted.json`.
- A step is not later than the date `due`. For everything that is already late, or due before: 20 January at the latest.
- At least 8 steps, and at most 6 findings in one. If two are due on the same day, ask the question from E01: which one closes more ways in?
- Never close the door on yourself. Read the warning in lesson 4 again before you write the step for SSH.

`accepted.json` contains the risks that Mrs. Bello accepts, at most three:

```text
[{"rule": "...", "thing": "...",
  "why": "why it cannot be repaired now",
  "instead": "what protects us in the meantime",
  "who": "who decided, and when",
  "until": "2027-..-.."}]
```

One of the things on this server may really not be repaired by you. Find out which one. "It is a lot of work" is not a reason.

### Part 3. The computer as it should be

Copy `server.txt` to `repaired.txt`, and change it until it describes the computer *after* your plan. With a new time in `taken`, new versions, without the doors that nobody needs, and so on. Then:

```bash
python3 audit.py repaired.txt rules.json advisories.json
diff server.txt repaired.txt | less
```

Only the accepted findings are left. **Everything in the second part of `RULES.md` still works.** It is easy to make a computer secure that nobody can use.

Is this only an exercise on paper? No. Large organisations work exactly like this: the wanted state is a text in Git, and programs make the computers equal to it, and report every difference.

### Part 4. Your own computer

Read `collect.sh` before you start it with `sudo`. All of it. You should do this with *every* script from the internet, and this one is from the internet too. It only reads. Do you see it?

Then:

```bash
sudo apt install -y iproute2
sudo bash collect.sh > own.txt
```

Write `own_rules.json` for your own computer: your doors, your people, your secrets, your data. The rules of the clinic do not fit. For the file of advisories, take `[]`, and look at `apt list --upgradable` instead. Then run your program.

`own.md`, at least 150 words: what was found, what each thing is, what you decided, what surprised you, and what your program *cannot* see. **`own.txt` and `own_rules.json` do not go into Git.** They are a map of your computer. Do you see why the clinic's file is in there anyway?

### Part 5. A copy that you have tried

Take your Ward Notes from Module 3, with some made-up notes in it. Make a copy of the database with `.backup` or `connection.backup()`, and write down the time and the hash of the copy. Now move the database away, as if it were gone. Restore it from the copy, start the site, and look at the notes.

`restore.txt`:

```text
start 2027-01-16T10:02:00
before 5d2f...(64 signs)   the copy
after 5d2f...(64 signs)    what you restored, before you started the site
end 2027-01-16T10:19:00
```

And under it, in one or two sentences: what took the longest? What would have been missing if the whole computer had burned?

### Part 6. One page for Mrs. Bello

`report.md`, 150 to 450 words, not one technical word.

- Can she go on using this computer? The first sentence.
- What was found, in words from her world. She does not need all lines. Choose.
- The thing from part 2. Say what you know, and what you do not know. Do not frighten her, and do not hide it.
- What *she* must do, today and this week. Whom must she ask, and whom must she perhaps tell?
- What will be different for the nurses, and what stays open until March.

### Part 7. Git

At least 12 commits while you work.

## Before you submit

```bash
python3 self_check.py | tee self_check.txt
```

It invents computers with problems, and looks whether your program finds them, all of them, and nothing else. Then it checks the form of your plan. Whether your plan is *wise*, only the auditor can say. Commit, push, and give the platform a link to the folder.

## A plan for the work

| Hours | Do |
| --- | --- |
| 1 | Read the rules and the snapshot with a pencil |
| 4 | The program and its tests, one rule after another |
| 2 | Think about the trace. Then the plan |
| 1 | The repaired computer |
| 1.5 | Your own computer |
| 1 | The copy, and the restore with a clock |
| 1 | The page for Mrs. Bello, read aloud |
| 0.5 | Self-check, submit |

## Out of scope

No attacks, not even on your own computer. You do not try whether a hole "really works". The owner, the rights and the version prove it, and a proof that breaks nothing is the better proof. No scans of other computers.
