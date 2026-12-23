---
id: c06
title: When the walls fall
minutes: 55
---

## Concept

You have done everything right: updates, keys, few rights. And one morning, all screens show a red page: *"Your files are encrypted. Pay."*

It can happen to anybody. The question on this morning is no longer "why". It is: **can we work again on Thursday?** And the answer was decided weeks ago, by somebody who did something very boring, or did not.

This lesson has two halves that belong together. The first: **a copy that survives** what destroys the original. The second: **a safe way to change a computer**, so that you dare to repair it at all. Both are about the same thing: *a way back*.

## Deep dive

**What attackers do before the red page.** In almost half of the break-ins in the report of 2026, ransomware played a part. The programs do not begin with your documents. They look for your *copies* first, and delete them. A backup that is always connected is, for the attacker, just another folder.

And today, many of them steal the data *before* they encrypt it. Then they threaten to publish it. A backup gives you your work back. It does not make the stolen copy disappear. So backups do not replace the first five lessons.

**The rule 3-2-1.** It is old, it is short, and CISA still recommends it:

- **3** copies of the data (the original counts as one),
- on **2** different kinds of media,
- **1** of them in another place.

Because of ransomware, two more numbers are often added: **1** copy that is *not connected* (or cannot be changed), and **0** mistakes in the last test.

Each number protects against a different kind of bad day:

| Bad day | Which number helps |
| --- | --- |
| The disk dies | 3: there is another copy |
| All disks of this type have the same fault | 2: another kind |
| Fire, water, a thief | 1 elsewhere |
| Ransomware | 1 not connected |
| The copy was empty all the time | 0: you have tried it |

**The last line is the most common one.** "We make a backup every night" describes a wish. Has anybody ever *restored* one? People find out on the worst day of the year that the job has saved an empty folder since March. **A backup that was never restored is a hope.** Test it, on another computer, at a fixed date, and compare the hash:

```python
import hashlib, tempfile
from pathlib import Path

def fingerprint(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]

with tempfile.TemporaryDirectory() as folder:
    original, copy, restored = (Path(folder) / name for name in ("notes.db", "copy.db", "restored.db"))
    original.write_bytes(b"three years of notes")
    before = fingerprint(original)
    copy.write_bytes(original.read_bytes())
    original.unlink()                                             # the bad day
    restored.write_bytes(copy.read_bytes())
    print("the same:", fingerprint(restored) == before)
```

It prints:

```text
the same: True
```

For a database that is running, do not simply copy the file. In the middle of a change, you get half of it. Every database has its own way. For SQLite: `sqlite3 notes.db ".backup copy.db"`, or `connection.backup()` in Python.

**Two numbers that Mrs. Bello must decide**, and not you:

- *How much work may we lose?* If the answer is "at most a day", a backup each week is wrong.
- *How long may it take until we work again?* If it is "four hours", and restoring takes two days, then there is a gap. Better to know it in January.

**Inner walls between computers.** On this morning, the second question is: how far did it come? If the reception computer, the server and the X-ray machine are in one network, and everybody can speak to everybody, the answer is "everywhere". Divide the network: the guests' WLAN sees nothing. The reception sees only the web page of the server, and not its other doors. The machine that cannot be updated speaks to one single computer. It is the bulkhead of a ship: water in one room is not a sunken ship.

**The first hour.** Module 7 is about this. For today, only the three most important sentences, for the wall next to the telephone:

1. *Take the computer off the network. Do not switch it off.* (The evidence is in its memory.)
2. *Disconnect the backups.*
3. *Call these people, from a telephone, in this order.* On paper. The list on the server is encrypted too.

### A safe way to change a computer

In the project, you will repair a server on which a clinic works. Here is the fear: "If I change something, and on Monday nothing works?" The fear is right. The answer is a method:

1. **One change at a time.** Otherwise you do not know which one it was.
2. **A way back, written down before.** A copy of the file: `cp -a sshd_config sshd_config.2027-01-15`. The command that restores it.
3. **A test, written down before.** Not "looks fine", but: "Ngozi signs in to the booking site and sees Monday."
4. **A good moment.** Tuesday evening. Not Friday at five.
5. **Say it before.** "On Tuesday from 19:00, the booking site is away for 30 minutes."
6. **The most dangerous hole first**, but small steps before large ones.
7. **Write down what you did.** Your future self has forgotten everything.

**Does it stay repaired?** Three months later, somebody has opened port 21 again, "only for a moment". Computers slowly move away from the state that you left. This is called **drift**. So you do not check once. You write down the wanted state as a *file*, and let a program compare, every night. This is exactly what your project is.

## Technical example

Two snapshots of a computer, one after the repair and one three months later. What has moved?

```python
WANTED = {"PasswordAuthentication": "no", "port 21": "closed", "group sudo": "sani", "last restore test": "2027-01-15"}
TODAY  = {"PasswordAuthentication": "no", "port 21": "open",   "group sudo": "sani, dike", "last restore test": "2027-01-15"}

for thing in WANTED:
    if WANTED[thing] != TODAY.get(thing):
        print(f"{thing}: should be {WANTED[thing]!r}, is {TODAY.get(thing)!r}")
```

It prints:

```text
port 21: should be 'closed', is 'open'
group sudo: should be 'sani', is 'sani, dike'
```

Two lines of difference. Each of them is a conversation and not an accusation: "Mr. Dike is in the group sudo. Do you know why?"

*Look at the last line of the lists.* It did not change, so the program says nothing. But a test from January is old in April. For some things, "nothing has changed" is exactly the problem. For these, compare with the *calendar*, and not with the last snapshot.

*What if the wanted state is wrong?* Then the program protects a mistake, very reliably. Read the file with a human, twice a year.

## Real-life scenario

In June 2017, a program called *NotPetya* spread around the world. It looked like ransomware, but there was no way back, even if you paid. One of the victims was Maersk, the company that moves about a fifth of the world's containers. Within minutes, tens of thousands of its computers were dead. Ships arrived, and nobody knew what was in the boxes.

They had backups of almost all servers. But one thing was missing: the *domain controllers*, the computers that know all accounts and all rights (lesson 5). There were about 150 of them. They copied everything to each other, all the time. So everybody had thought: "We have 150 copies." All 150 were destroyed at the same moment.

Except one. In an office in West Africa, the power had failed before the attack. The computer there was off, and so it was not connected. (The magazine *Wired* wrote that it was in Ghana. The security chief of Maersk said later that it was in Lagos, Nigeria. Even about famous stories, sources disagree. Say so, when you tell them.)

*What saved one of the largest companies of the world?* A power cut. A copy that was *not connected*, by pure luck. Somebody flew to England with the data, and from it they rebuilt everything: 4,000 servers and 45,000 computers, in ten days.

*What was the mistake in the thought "we have 150 copies"?* They were not backups. They were mirrors. A mirror also shows the fire.

*What if they had asked "what do we need first, to restore everything else"?* They would have found the hole on paper.

*How do you get what they had by luck?* You pull the plug yourself. A disk that is connected only during the backup costs less than this story takes to tell.

## Common mistakes

- "It is in the cloud, so it is safe." Synchronised folders copy the encrypted files too, very quickly.
- The backup disk is always connected.
- The key for the encrypted backup is only on the computer that burned.
- Never restored. Or restored only one file, and never the whole thing.
- The backup belongs to the same administrator account as everything else.
- Many changes in one evening, without a way back.
- The emergency plan is on the server.

## Check yourself

1. Which of the numbers 3, 2, 1, 1, 0 does your own computer have today? Be honest.
2. Why is a mirror not a backup?
3. A colleague says: "The backup job is green every night." What do you ask?
4. Mrs. Bello says: "We may lose nothing at all." How do you explain what this costs?
5. You want to change the SSH settings of a server in another city. Write down your steps, with the way back.

## Sources

Composed from CISA's *#StopRansomware Guide* and its page on backups, the *2026 Data Breach Investigations Report* by Verizon, NIST SP 800-123 (*Guide to General Server Security*), and the reports about NotPetya and Maersk in *Wired* (Andy Greenberg, 2018), *CSO* and *Dark Reading* (2019).
