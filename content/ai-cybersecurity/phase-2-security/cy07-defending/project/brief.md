# Project: The night at Kola Pharmacy

## The real problem

Most companies that are attacked had the logs that would have shown it. Nobody read them, and nobody had written the
rules that turn a log into an alert. When the morning comes, somebody must find out what happened, stop it, bring the
systems back and tell the owner the truth, with the evidence.

This is the work of a *detection engineer* and an *incident responder*. It is one of the most wanted jobs in security,
and it is entirely defensive.

## The situation

**Mrs. Adeyemi**, the owner of Kola Pharmacy, writes:

> This morning the till in the main branch could not open the price list. Every file ends in .locked, and there is a
> note on the screen that asks for money. Emeka says he has all the logs from last night, but he has never had time to
> read them.
>
> I need to know three things. What happened? Is it over? And did anybody see our customers' prescriptions?

## Where to build it

On your own computer, in WSL, a virtual machine or a codespace. Make a folder `cy07-kola-incident` in your solutions
repo, and download the project files into it. You need Python and PyYAML, nothing else.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pyyaml
pip freeze | grep -i "^pyyaml=" > requirements.txt
printf "lab/\n.venv/\n__pycache__/\n" > .gitignore
python3 make_lab.py          # writes lab/, the night of 12 to 13 February
cat lab/README.txt
```

**Everything in the lab is made up and harmless.** The people, the company, the addresses (from ranges reserved for
documentation), the domain names, and the "samples": short text and bytes that look like traces of an attack, so that
you can recognise them. Nothing in it is a program, and nothing can run.

## What you build

```text
cy07-kola-incident/
  engines.py  make_lab.py  self_check.py      (given, never changed)
  detections/
    *.yml            1. Sigma rules, at least 8
    *.yar            2. YARA rules, at least 2
    *.rules          3. Suricata rules, at least 4
  hunt.py            4. what one event cannot show
  timeline.csv       5. the night, in order, in UTC
  findings.json      6. what happened, with evidence and a fix
  report.md          7. the incident report for Mrs. Adeyemi
  requirements.txt  .gitignore  self_check.txt
```

### Part 1. Read before you write

Open every file in `lab/` and read it with your eyes, once. Use `grep`, `head`, `jq` or a few lines of Python. Write
down in your notes what is normal in each log: who logs in, which programs start, which names are called. You cannot
recognise the strange without knowing the ordinary.

Then make a first list: which steps of an attack do you see, in which log, at what time? Lesson 1's table helps.

### Part 2. Sigma rules for the logs

Write at least 8 Sigma rules in `detections/`, one rule in each `.yml` file. Together, they must see:

- the scheduled task that brings the program back after a restart;
- the deleted shadow copies;
- the bucket that was opened to everybody, and the anonymous reads of prescriptions;
- the new key for a service account, and the console login without a second factor;
- the probes against the shop's website;
- the chatbot's tool calls after the poisoned review.

Every rule has a `title`, an `id` (a UUID: `python3 -c "import uuid; print(uuid.uuid4())"`), a `description` that a
manager understands, a `logsource` (see `LOGSOURCES` in `make_lab.py`), a `level`, its `falsepositives`, and at least
one ATT&CK tag like `attack.t1490`.

Test each rule on ordinary events as hard as on the attack. A rule that fires on one ordinary event fails the check.

```python
import json
from engines import load_sigma, sigma_matches
from make_lab import LOGSOURCES

rule = load_sigma(open("detections/proc_shadow_copies_deleted.yml").read())
events = [json.loads(line) for line in open("lab/process.jsonl")]
print([e["RecordID"] for e in events if sigma_matches(rule, e, LOGSOURCES["process.jsonl"])])
```

### Part 3. YARA rules for the samples

`lab/samples/` holds two files of the attack and four ordinary files from the same computer. Write YARA rules that
recognise both files of the attack and none of the others. Some of the ordinary files were written to catch careless
rules: an IT newsletter that names the ransom note, and a backup manual that talks about locked and encrypted files.

### Part 4. Suricata rules for the network

Write rules for `lab/network.jsonl`: for the website probes (behaviour, so they must work on any night), and for the
names that the attack called (indicators for this incident). Mark which is which with a comment.

### Part 5. hunt.py

Two questions cannot be answered by one event. `python3 hunt.py lab/` must print JSON:

```text
{"spraying": [{"ip": "...", "users": 13, "succeeded": ["..."]}],
 "beacons": [{"src": "...", "sni": "...", "every_seconds": 45, "calls": 325}]}
```

Your E01, E02 and E06 are most of it. Nothing ordinary may appear: not the scanner that tries `root`, not Amaka's typo,
not Kemi's news, not Kola's own backup.

### Part 6. The timeline and the findings

`timeline.csv` has the columns `time,source,event_id,what`, one row for each step of the attack at its **first**
moment, times in UTC like `2027-02-12T22:41:59Z`, in order. `event_id` is the event's id from its log, or `auth.log:N`
for line N of the login log. Your E08 does the hard part.

`findings.json` is a list of at least 8 findings:

```text
[{"title": "Password spraying against jump-01 found the weak password of ...",
  "tactic": "Credential Access",
  "evidence": ["auth.log:73", "auth.log:86"],
  "detected_by": "hunt.py",
  "fix": "What prevents it next time, in a sentence that somebody can do",
  "confidence": "known"}, ...]
```

`tactic` is an ATT&CK tactic. Together, the findings cover at least Initial Access, Credential Access, Persistence,
Command and Control, Exfiltration and Impact. `confidence` is `known`, `likely` or `possible`, as in lesson 7.
`detected_by` names your own files.

### Part 7. The report

`report.md`, 500 to 1600 words, for Mrs. Adeyemi and her lawyer:

- **Summary:** what happened, in the first paragraph, in plain words. Answer her three questions.
- **Timeline:** the steps, with times in UTC.
- **How it was detected:** which rule or hunt sees which step, and how you tested them.
- **Response:** what to contain, eradicate and recover, in the right order, and what *not* to do (switch off pos-01).
- **What we do not know:** honestly. You have logs, not the memory of the till server.
- **Lessons:** what to change, without blaming a person.

Name the address of the attacker, the account that fell, and the bucket. **Describe what happened, not how to do it.**
The report may be read by many people, and a recipe helps only the wrong ones.

### Part 8. Git

At least 10 commits while you work, for example one for each rule with the test you did. No `lab/` folder, because
anybody can make it again with `make_lab.py`.

## Before you submit

```bash
python3 self_check.py | tee self_check.txt
```

It makes the night of the incident again, and a second night with other addresses, names, times and ids, and runs your
rules and your hunt on both. A rule that knows only the ids or addresses of one night passes the first and fails the
second. It says *what* is wrong, not where.

**Write Parts 2 to 5 before you run it.** The ordinary events that it tests against are in your lab. Find them yourself.

Commit, push, and give the platform a link to the folder.

## Going further (optional)

Install the real tools on your own computer, and run your rules with them: `sigma-cli` to convert your `.yml` files,
`yara detections/*.yar lab/samples/`, and Suricata with your `.rules` on a recording of your own home network. Write in
`report.md` what differed.

## A plan for the work

| Hours | Do |
| --- | --- |
| 1.5 | Read every log. Notes on what is normal. First list of steps |
| 3 | Sigma rules, each tested on the attack and on ordinary events |
| 1.5 | YARA and Suricata rules |
| 2 | hunt.py |
| 1.5 | Timeline and findings |
| 2 | The report, read aloud once. Self-check. Submit |

## Out of scope

No attack tools, no scans, and no other data than the lab. If you want to see attacks from the other side, use
laboratories that are made for it. Here, you are the one who notices.
