# Worked examples: from "what could happen?" to "here is the proof"

The examples follow one small clinic through a week. Each uses one lesson, and together they are what you do in the project.

## Example 1. Real life: ten risks on one page

**The question.** Mrs. Bello has money for *three* protections this year. Which?

She asks everybody for one fear: the nurse, the cleaner, the accountant. Then they talk about the numbers until nobody protests.

| Risk | L | I | Why these numbers |
| --- | --- | --- | --- |
| Power cut damages the notes | 4 | 3 | it happened twice last year |
| Laptop is stolen from the desk | 3 | 4 | two break-ins in this street |
| A nurse who left still has her account | 4 | 3 | we have never removed one |
| Ransomware by email | 2 | 5 | a clinic in the next town, in May |
| Somebody guesses a password | 3 | 3 | no limit on attempts |
| Water damage | 1 | 4 | the pipe is new |

```python
risks = {"power cut": (4, 3), "laptop stolen": (3, 4), "old accounts": (4, 3), "ransomware": (2, 5), "guessed password": (3, 3), "water": (1, 4)}
helps = {
    "tested backup away from the building": ["power cut", "ransomware", "laptop stolen", "water"],
    "checklist for people who leave": ["old accounts"],
    "disk encryption": ["laptop stolen"],
    "limit on login attempts": ["guessed password"],
}
def total(names):
    return sum(likelihood * impact for likelihood, impact in (risks[n] for n in names))

for protection, names in sorted(helps.items(), key=lambda item: -total(item[1])):
    print(f"{total(names):>2}  {protection}: {', '.join(names)}")
```

It prints:

```text
38  tested backup away from the building: power cut, ransomware, laptop stolen, water
12  checklist for people who leave: old accounts
12  disk encryption: laptop stolen
 9  limit on login attempts: guessed password
```

The backup touches four risks. It comes first, although no single risk is called "backup". Then the checklist, which costs nothing, and the encryption.

**What if** she had asked only the computer expert? The old accounts would be missing. The cleaner knew about them: "Sister Grace still comes in on Sundays, to print something."

## Example 2. Technical: the threat that nobody could see in the code

**The question.** "User A cannot read the notes of user B. We have a test. So are the notes private?"

Draw the *whole* path of a note, and look at each place where it stays:

```python
places = {
    "the page in the browser": "only the owner, checked by the server",
    "notes.db on the computer": None,
    "nightly copy on the USB disk": None,
    "server log": "contains no note text",
    "the browser's memory": "no-store header",
}
for place, protection in places.items():
    print("ok   " if protection else "OPEN ", place, "-", protection or "whoever holds it can read everything")
```

It prints:

```text
ok    the page in the browser - only the owner, checked by the server
OPEN  notes.db on the computer - whoever holds it can read everything
OPEN  nightly copy on the USB disk - whoever holds it can read everything
ok    server log - contains no note text
ok    the browser's memory - no-store header
```

The test is right. It answers a smaller question than people think.

**What if** we encrypt the USB copy? Then a stolen disk is only a stolen disk. The key must not be on the same disk, and someone else needs a second copy of it. Write that into the plan as well.

## Example 3. Technical: a receipt for evidence

**The question.** You copy a log file as evidence. In three months, somebody asks: "How do we know that *you* did not change it?"

```python
import hashlib

evidence = b"Jan 20 02:27:16 main sshd[812]: Accepted password for backup from 203.0.113.61\n"
receipt = hashlib.sha256(evidence).hexdigest()
print("written into the diary on 21 January:", receipt[:16], "...")

three_months_later = evidence
print("unchanged:", hashlib.sha256(three_months_later).hexdigest() == receipt)

one_space_more = evidence.replace(b"for backup", b"for  backup")
print("one more space:", hashlib.sha256(one_space_more).hexdigest() == receipt)
```

It prints:

```text
written into the diary on 21 January: 76e9bea59c15add7 ...
unchanged: True
one more space: False
```

**What if** the receipt lies in the same folder as the file? Then whoever changes the file also changes the receipt. Send it to a second person on the first day. An email with a date is enough. Now two people would have to lie.

## Example 4. Technical: reading a scan like a professional

**The question.** A tool says "5 open ports, 1 critical". What do you write?

First, separate what you know from what you suppose:

```python
found = [
    (22, "OpenSSH 9.6", True, "the nephew, to maintain the computer"),
    (631, "CUPS 2.4", True, "the printer"),
    (5000, "upnp", False, "our notes site: I started it myself"),
    (5900, "vnc", False, None),
]
for port, name, sure, needed_by in found:
    knowledge = "the program said so" if sure else "a guess from the number"
    print(f"{port:<5} {name:<12} ({knowledge}) -> {'needed by ' + needed_by if needed_by else 'NOBODY KNOWS. Ask today.'}")
```

It prints:

```text
22    OpenSSH 9.6  (the program said so) -> needed by the nephew, to maintain the computer
631   CUPS 2.4     (the program said so) -> needed by the printer
5000  upnp         (a guess from the number) -> needed by our notes site: I started it myself
5900  vnc          (a guess from the number) -> NOBODY KNOWS. Ask today.
```

Port 5900 is usually VNC, a program to control a screen from a distance. The scan cannot say whether it is dangerous. *The missing name in the last column* is what makes it urgent.

**What if** you simply close it? Perhaps it is the X-ray company's access, and tomorrow the machine cannot be repaired. Ask first, then close, and write down who said what.

## Example 5. Real life: the same finding, written twice

**The question.** You found that anybody can try passwords without limit. Which text gets it repaired?

> **Version 1.** *Missing rate limiting on authentication endpoint (CWE-307). Severity: High. An attacker may perform brute-force attacks. Recommendation: implement rate limiting.*

> **Version 2.** *Somebody can try passwords all night, and nobody will notice. I tried 200 wrong passwords for my own test account in 40 seconds, and the site answered each time. With a simple password, an account would be open by the morning. Repair: after 5 wrong attempts, wait 5 minutes. It is about 15 lines in `app.py`. To check it: try 6 wrong passwords, and the sixth must be refused. Risk: high for accounts with simple passwords, low for the long ones that we already demand.*

Both are correct. Mrs. Bello understands the second one, and the nephew can start at once.

**What if** you send only version 1? She asks the nephew what it means. He does not want to admit that he does not know, and says "nothing serious".

**What if** you leave out the last sentence of version 2? Then you make it sound worse than it is. The site already demands 15 characters. An honest report also says what is *good*. People believe you when you are fair.
