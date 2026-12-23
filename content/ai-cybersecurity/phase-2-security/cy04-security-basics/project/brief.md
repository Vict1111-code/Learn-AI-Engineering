# Project: Is Ward Notes ready for the clinic?

## The real problem

Every week, somewhere, a small organisation switches on a new system. A shop, a school, a clinic. Somebody asks: "Is it secure?" The one who built it says "yes", because he worked hard and because he does not see his own mistakes. Three months later, everybody knows the answer.

A professional answers differently: *"Here is what could go wrong, in order. Here is what we did about it. Here is what I looked at, with permission, and what I found. Here is what I did not look at. And here is one page that you can understand without me."*

This is a **security review**. People earn their living with it, and after this week you will have made one.

## The situation

**Mrs. Bello** writes:

> You have built the notes site. Before I give it to the nurses, I want to know what can go wrong. Not "nothing". I am old enough to know that there is always something.
>
> Also: my nephew has discovered this Nmap. He scanned our network on Monday and again on Friday. He sent me two files that I cannot read, and he says "looks fine". Does it?

You do two things: a complete review of **your own** site on **your own** computer, and an opinion on the nephew's two scans.

## Where to build it

In a codespace, WSL or a virtual machine. Make a folder `cy04-security-review` in your solutions repo, and download the four project files into it.

```bash
sudo apt update && sudo apt install -y nmap
python3 -m venv .venv
source .venv/bin/activate
pip install pytest
```

**Everything in the clinic's files is made up.** No such network exists. You scan only `127.0.0.1`.

## What you build

```text
cy04-security-review/
  self_check.py  clinic_permission.json  monday.xml  friday.xml      (given)
  permission.md     permission.json        1. the permission for your own test
  threat-model.md   model.json             2. what can go wrong, in words and as data
  proof.md                                 3. one new protection, before and after
  scans/before.xml  during.xml  after.xml  RECEIPT.txt               4. your own scans
  scan-report.md                              and what they show
  scan_report.py    test_scan_report.py    5. your program
  clinic.md                                6. the nephew's scans
  summary.md                               7. one page for Mrs. Bello
  self_check.txt                              the output of self_check.py
```

### Part 1. The permission, although it is your own computer

Write `permission.md`: a letter with the seven points from lesson 6, from the owner of the computer (you) to the tester (also you). Sign it. It feels silly, and this is the point: you practise on yourself, so that it is a habit when it matters. If you use a codespace, the computer belongs to GitHub. Think about what this means for your letter: you may scan `127.0.0.1` *inside* your own codespace, and nothing else.

`permission.json` says the same as data, in the form from E07. **All hours are UTC.** Networks: only `127.0.0.1`.

Commit both **before** the first scan. The order is visible in Git.

### Part 2. The threat model

`threat-model.md` answers the four questions, with one heading for each. It contains a drawing with the trust boundaries, made with characters or as a picture.

`model.json` is the same as data:

```text
{
  "zones": {"browser": "internet", "app.py": "clinic", ...},
  "flows": [{"from": "browser", "to": "app.py", "data": "name and password", "protection": "..."}, ...],
  "threats": [
    {"name": "Old accounts",
     "threat": "A nurse who left the clinic signs in with her old account, because nobody removed it, and ...",
     "where": "browser -> app.py",
     "stride": "S", "source": "insider",
     "likelihood": 4, "impact": 3, "why": "it was like this at the last system",
     "answer": "reduce", "protection": "...", "who": "Mrs. Bello", "status": "planned"},
    ...
  ]
}
```

- **At least 10 threats**, in the order of E01. `where` is a place, or an arrow written as `from -> to`.
- `source` is `outsider`, `insider` or `accident`. At least two accidents and one insider.
- `answer` is `reduce`, `avoid`, `share` or `accept`. `status` is `done`, `planned` or `accepted`.
- At least 5 of the 6 STRIDE letters. If one letter gives you nothing, say so in `threat-model.md`.
- Every arrow over a trust boundary without protection needs a threat.
- Accept at least one risk, and write who decided this and when you will look again.

Take your `SECURITY.md` from the last project. You already wrote down what the site does *not* protect. This is where it becomes a plan.

### Part 3. Question 4: did it work?

Choose **one** of your top five threats that is still open, and repair it in your notes site from Module 3. A limit on login attempts, an encrypted backup, sign-out after some minutes, a session that ends when an account is removed: you decide, and say why.

`proof.md` contains:

- the name of the threat, exactly as in `model.json`, and why you chose it,
- the test or command that shows the problem **before**, with its output,
- the same one **after**, with its output,
- the link to the commit in your Ward Notes,
- what it still does *not* protect. For example: can an attacker now lock out Ngozi on purpose, by typing wrong passwords for her?

### Part 4. Your own scans

Three times, the same command, with all ports:

```bash
mkdir -p scans
nmap -sT -sV -p- -oX scans/before.xml 127.0.0.1
# start your notes site in a second terminal, then:
nmap -sT -sV -p- -oX scans/during.xml 127.0.0.1
# stop the site, then:
nmap -sT -sV -p- -oX scans/after.xml 127.0.0.1
sha256sum scans/*.xml > scans/RECEIPT.txt
```

`-sV` needs a minute or two if it does not recognise a program.

`scan-report.md`: a table with **every** open port. Which program is it? How do you know (did Nmap ask, or guess)? Who needs it? From where can it be reached? You will find ports that you did not expect. `sudo ss -tlnp` shows which program each one belongs to. "I do not know" is allowed if you write what you tried. Then say from where you looked, and what a scan cannot see.

### Part 5. The program

`python3 scan_report.py permission.json before.xml after.xml` prints:

```text
SCAN REPORT
Before: 2027-01-04 21:00 UTC
After:  2027-01-08 21:10 UTC
Open ports now: 6

CHANGE   ADDRESS          PORT       SERVICE
new      192.168.1.9      631/tcp    CUPS 2.4
gone     192.168.1.20     21/tcp     ftp?

WITHOUT PERMISSION, not examined:
192.168.1.44     not in the permission
```

- Join your functions from E06 and E07. The time of a scan is the attribute `start` of `<nmaprun>`: seconds since 1970. `datetime.fromtimestamp(int(...), timezone.utc)`.
- **Permission comes first.** A computer that `why_not` refuses, in either scan, is named with the reason, and *nothing* about its ports appears, also not in the number.
- If nothing changed, print `Nothing changed.` instead of the table. The last part appears only if there is something in it.
- The exit code is 1 if anything was scanned without permission, otherwise 0. Wrong use, missing files, wrong files and a permission with a gap: a clear sentence and a failure code. Never a traceback.
- `test_scan_report.py`: at least 8 tests of your own.

### Part 6. `clinic.md`: does it "look fine"?

Run your program on the nephew's scans, with `clinic_permission.json`. Then **also open the two XML files and read them yourself.** At most one page and a half:

1. The answer to Mrs. Bello, in the first sentence.
2. What must happen **today**, and by whom. One thing here is not a finding, but an emergency. Which one, and how do you know?
3. Each change: what is it, how sure are you, is it good or bad, and whom would you ask?
4. What the nephew did wrong, in a kind way. There is more than one thing.
5. What the comparison **cannot** tell you. Look at how the two scans were made.

### Part 7. `summary.md`: one page for Mrs. Bello

At most 350 words, and not one technical word. Can the nurses use the site? What are the three greatest risks? What have you done, what must *she* do, and what did you not look at? Read it aloud to somebody who does not work with computers. If they ask what a word means, change the word.

### Part 8. Git

At least 10 commits while you work. No recordings, no database, no keys.

## Before you submit

```bash
python3 self_check.py | tee self_check.txt
```

It checks the form, and it tests your program on networks that it invents. It cannot see whether your threats are *good*. The auditor can. Commit, push, and give the platform a link to the folder.

## A plan for the work

| Hours | Do |
| --- | --- |
| 1 | The permission, both files. Commit before anything else |
| 2.5 | Drawing, then threats. If possible, one hour of it with another person |
| 2.5 | The program, with its tests |
| 1 | Your three scans, and what each port is |
| 2 | One protection, before and after |
| 1.5 | The nephew's scans |
| 1 | The page for Mrs. Bello, read aloud |
| 0.5 | Self-check, read everything once more, submit |

## Out of scope

No attacks, no guessing of passwords on anything but your own test account, no scans of any other computer. Attacking begins in Module 5, and only in a laboratory.
