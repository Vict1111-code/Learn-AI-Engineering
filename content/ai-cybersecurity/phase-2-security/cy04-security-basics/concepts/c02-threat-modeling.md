---
id: c02
title: Threat modeling, or thinking before building
minutes: 55
---

## Concept

In the last lesson, you ranked risks. But where does the list come from? From "what comes to my mind"? Then you will find what you already fear.

**Threat modeling** is a way to find problems *systematically*, on paper, before they cost anything. It consists of four questions. They were made popular by Adam Shostack, and they are so simple that you will remember them for ever:

1. **What are we working on?** Draw it.
2. **What can go wrong?** Go through the drawing, piece by piece.
3. **What are we going to do about it?** Reduce, avoid, share or accept, for each one.
4. **Did we do a good job?** Test it, and look again when something changes.

You need a pencil. You do not need to be a hacker. The nurse who uses the system finds threats that no hacker would think of, because she knows what happens at 3 in the morning.

## Deep dive

**Question 1: draw it.** The usual drawing is called a **data flow diagram**. It has only five kinds of things:

| Thing | Drawn as | In your notes site |
| --- | --- | --- |
| Person or system outside your control | rectangle | the nurse's browser |
| Program | circle | `app.py` |
| Place where data stays | two lines | `notes.db`, the backup, the log |
| Flow of data | arrow with a name | "name and password" |
| **Trust boundary** | dashed line | between the browser and the program |

The dashed line is the most valuable one. **A trust boundary is where data comes from someone you trust less.** Everything that you check, you check there. On one side of it: a browser that belongs to anybody. On the other: your program, which must not believe a word.

```text
            name, password, text  .              SQL with ?
+---------+                       .   (------)               ==========
| browser | ----------------------.-> (app.py) ------------>  notes.db
|         | <---------------------.-- (      ) <------------ ==========
+---------+                       .   (------)                   |
            pages, cookie         .                              | nightly copy
                                  .                . . . . . . . | . . . . . . .
                         trust boundary                          v
                                               trust boundary  ==========
                                                                USB disk
                                                               ==========
```

Look at the arrow to the backup. In the last module, you protected every page. Did you think of the USB disk in the drawer? The drawing did.

**Question 2: what can go wrong?** Go to each arrow and each box, and ask six questions. Their first letters make the word **STRIDE**, an idea from Microsoft:

| | Can somebody... | It breaks | A protection |
| --- | --- | --- | --- |
| **S**poofing | pretend to be somebody else? | knowing who it is | passwords, second factor |
| **T**ampering | change data secretly? | integrity | parameters, signatures, permissions |
| **R**epudiation | do something and deny it later? | proof | logs with name and time |
| **I**nformation disclosure | read what is not theirs? | confidentiality | owner checks, encryption |
| **D**enial of service | make it unusable? | availability | limits, backups |
| **E**levation of privilege | do more than they are allowed? | permission | checks on the server |

STRIDE is a checklist against forgetting. It is not a prize for finding six threats everywhere. If a letter gives nothing, go on.

**Not every letter fits everywhere.** A classic table says where to look first. A person outside can be imitated, or can deny. A program can suffer from all six. A store of data can be changed, read, or made unusable, and if it holds logs, it matters for denying too. A flow can be changed, read, or cut.

```python
FITS = {"outside": "SR", "program": "STRIDE", "store": "TRID", "flow": "TID"}
WORD = {"S": "pretend", "T": "change", "R": "deny", "I": "read", "D": "block", "E": "do more than allowed"}

elements = [("browser", "outside"), ("app.py", "program"), ("backup disk", "store"), ("login form -> app.py", "flow")]
for name, kind in elements:
    print(f"{name:<21}", ", ".join(WORD[letter] for letter in FITS[kind]))
print("questions to ask:", sum(len(FITS[kind]) for _, kind in elements))
```

It prints:

```text
browser               pretend, deny
app.py                pretend, change, deny, read, block, do more than allowed
backup disk           change, deny, read, block
login form -> app.py  change, read, block
questions to ask: 15
```

Fifteen questions for four pieces. In an hour with two people, you can go through your whole site.

**Write threats as sentences.** "Hacking" is not a threat, it is a feeling. A good one has *who, does what, how, and so what*:

> A former nurse signs in with her old account, because nobody removed it, and reads her colleagues' notes.

From this sentence, everybody sees the protection at once. If you cannot write the sentence, you have not understood the threat yet.

**Question 3: what do we do?** For each threat, one of the four answers from lesson 1, plus *who* and *until when*. A threat without a name next to it is a decoration.

**Question 4: did we do a good job?** The best answer is a **test**. For "user A reads the note of user B", you already have one. For "a former nurse", the test is: remove an account, and try to use the session that is still open. (Try it on your site. Think about why it works.)

## Technical example

A threat model can be data. Then a program can find what a tired human overlooks: *which flows cross a trust boundary, and have no protection yet?*

```python
zones = {"browser": "internet", "app.py": "clinic", "notes.db": "clinic", "USB disk": "drawer", "nurse's phone": "internet"}

flows = [
    {"from": "browser", "to": "app.py", "data": "password", "protection": "length check, one message, scrypt"},
    {"from": "app.py", "to": "notes.db", "data": "notes", "protection": ""},
    {"from": "notes.db", "to": "USB disk", "data": "all notes and all password hashes", "protection": ""},
    {"from": "app.py", "to": "nurse's phone", "data": "pages", "protection": ""},
]

for f in flows:
    crosses = zones[f["from"]] != zones[f["to"]]
    if crosses and not f["protection"]:
        print(f"CHECK: {f['data']} go from {f['from']} ({zones[f['from']]}) to {f['to']} ({zones[f['to']]})")
```

It prints:

```text
CHECK: all notes and all password hashes go from notes.db (clinic) to USB disk (drawer)
CHECK: pages go from app.py (clinic) to nurse's phone (internet)
```

The database connection is not on the list, because both ends are inside the same zone. The other two are, and both are real problems in the site that you built. The backup is a readable copy of everything. And the pages go to the phone without encryption, as long as you use `http://`.

*What if the zones are wrong?* If you write that the USB disk is in the zone "clinic", the most serious line disappears. The program is only as good as question 1. This is why the drawing comes first, and why you show it to someone else.

## Real-life scenario

A school builds a small system: parents see their child's marks. The team thinks about hackers for two weeks. They add a strong password rule and encrypt everything.

On a Friday afternoon, a teacher asks to see the drawing. She puts her finger on the arrow between "teacher" and "marks" and asks: "What if a pupil sits at my computer while I am at the photocopier?"

Silence. Nobody had thought of it. It happens *every day*.

*What did it cost to find?* Ten minutes, with a pencil.

*What did they do?* The system signs teachers out after five minutes, and sends the teacher a short message for every changed mark. The first is a small protection. The second is a great one: it answers *repudiation* and *tampering* together.

*What if they had asked only programmers?* They would have found programmers' threats. Ask the people who use the system, and the people who clean the building.

*What if the drawing had been made after the system was finished?* The same question would have cost a month. A line in a drawing can be moved with an eraser.

## Common mistakes

- Starting with attacks and not with the drawing.
- A drawing with forty boxes. Begin with five. You can always look closer at one.
- Forgetting the backup, the log, the printer, and the person who repairs the computer.
- Trust boundaries only at the edge of the building. Between two colleagues, there can be one as well.
- A beautiful document that nobody opens again. Put the threats where the work is.
- Doing it alone.

## Check yourself

1. Say the four questions without looking.
2. What is a trust boundary? Find three in a hospital, without any computer.
3. Take the arrow "note text from the browser to app.py". Find one threat each for T, I and D.
4. Make a threat out of the word "virus": who, does what, how, and so what?
5. Your friend says: "We use a famous cloud company, so we do not need this." What do you answer?

## Sources

Composed from Adam Shostack's four-question framework and his quick-start guide, the *Threat Modeling Manifesto*, the OWASP Threat Modeling Cheat Sheet, and Microsoft's STRIDE. The table of what fits where is the common "STRIDE per element" chart.
