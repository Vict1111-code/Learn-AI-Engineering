---
id: c01
title: Risk, or what to worry about first
minutes: 45
---

## Concept

You can never protect everything. There is not enough money, and there are not enough hours. Security is therefore the art of choosing: *what do we protect first, and what do we knowingly leave?*

The tool for this choice is **risk**. A risk has two sides:

- **Likelihood**: how probable is it that this happens?
- **Impact**: how much does it hurt if it does?

A meteorite on the clinic has an enormous impact and almost no likelihood. A lost pen has a high likelihood and no impact. Neither deserves your Monday morning. A stolen laptop with patient files, in a city where laptops are stolen every day, does.

Four words that people mix up all the time:

| Word | Meaning | In the clinic |
| --- | --- | --- |
| **Asset** | what is worth protecting | the patient files |
| **Threat** | what could harm it | a thief, a fire, a mistake |
| **Vulnerability** | the weak point that lets it happen | the laptop has no disk encryption |
| **Risk** | the threat and the weak point together: how likely, how bad | "The laptop is stolen, and strangers read the files" |

A threat without a weak point is not a risk for you. A weak point that nobody can reach is a small one.

## Deep dive

**What does "hurt" mean?** Security people check three things, and you should ask about all three every time:

- **Confidentiality**: only the right people can read it. *The files are on the internet.*
- **Integrity**: it is correct, and nobody changed it secretly. *Somebody changed a blood type.*
- **Availability**: it is there when you need it. *The computer is locked by ransomware, and a patient is waiting.*

Beginners think only of the first. In a clinic, the other two can kill.

**Giving numbers.** Use a scale from 1 to 5 for both sides, and multiply. The scale is worthless until everybody means the same by "4". So write it down first:

| | Likelihood | Impact |
| --- | --- | --- |
| 1 | less than once in ten years | annoying for an hour |
| 2 | once in a few years | a day of work lost |
| 3 | about once a year | a week of trouble, some money |
| 4 | a few times a year | patients harmed in their privacy, serious money, a report to the authorities |
| 5 | every month | a life in danger, or the end of the clinic |

```python
def score(likelihood, impact):
    return likelihood * impact

risks = [
    ("Laptop with patient files is stolen", 3, 4),
    ("Ransomware locks all computers", 2, 5),
    ("Power cut damages the database", 4, 3),
    ("Somebody guesses the Wi-Fi password", 3, 2),
    ("Meteorite", 1, 5),
]

for name, likelihood, impact in sorted(risks, key=lambda r: score(r[1], r[2]), reverse=True):
    print(f"{score(likelihood, impact):>2}  {name}")
```

It prints:

```text
12  Laptop with patient files is stolen
12  Power cut damages the database
10  Ransomware locks all computers
 6  Somebody guesses the Wi-Fi password
 5  Meteorite
```

Two risks have 12, and they are very different. One is about secrets and the other about electricity. The number does not decide for you. It *starts the right conversation*, and shows where people disagree. When the nurse says "likelihood 5" and the manager says "1", you have just learned something important.

**Be honest about the numbers.** "3 times 4 is 12" looks like mathematics. It is two opinions, multiplied. The order is useful, and the difference between 12 and 11 means nothing. For this reason, always write *why* next to each number. A reason can be checked. A number alone cannot.

**Four things you can do with a risk.** There is always a choice:

1. **Reduce it.** Encrypt the disk. This is what most people mean by "security".
2. **Avoid it.** Do not keep the data at all. *What you do not have cannot be stolen.* It is the most underrated answer, and often free.
3. **Share it.** Insurance, or a company that hosts the system and is responsible for it. The blame is never completely shared: your patients trusted *you*.
4. **Accept it.** Write down that you know, who decided, and when you will look again. "We forgot" and "we decided" look the same from outside, until the day it happens.

**What is left** after your protection is the *residual risk*. It is never zero. Whoever promises you zero is selling something.

**Cheap first.** A protection has a price as well. Look for the ones that cost little and lower several risks at once. For small organisations, the same few come up again and again: updates, a second factor for logins, tested backups, disk encryption, and removing the accounts of people who left.

## Technical example

You can test a protection on paper before you pay for it. Give each risk its numbers *before* and *after*, and see what you get for your money:

```python
plans = [
    # protection, cost, [(likelihood before, impact before, likelihood after, impact after), ...]
    ("Encrypt the laptops", 0, [(3, 4, 3, 1)]),
    ("Backup, tested each month", 60, [(2, 5, 2, 2), (4, 3, 4, 1)]),
    ("Expensive firewall", 2000, [(3, 2, 2, 2)]),
]

for name, cost, risks in plans:
    before = sum(a * b for a, b, _, _ in risks)
    after = sum(c * d for _, _, c, d in risks)
    print(f"{name:<27} {before:>2} -> {after:>2}   lowers risk by {before - after:>2}, costs {cost}")
```

It prints:

```text
Encrypt the laptops         12 ->  3   lowers risk by  9, costs 0
Backup, tested each month   22 ->  8   lowers risk by 14, costs 60
Expensive firewall           6 ->  4   lowers risk by  2, costs 2000
```

Look at the first line. Encryption does *not* make theft less likely. The thief still comes. It changes the impact: he has a laptop, and not 400 patient files. A protection lowers one side or the other, and it helps to say which.

And the expensive one is the weakest. This is common. Shiny boxes are easier to buy than a boring backup test on the first Monday of the month.

## Real-life scenario

A small pharmacy pays for a security camera, an alarm, and antivirus software. The owner is proud. He has never tested his backup, because "the computer does it by itself".

In March, a cheap power strip fails, and the disk with the stock and the customers' prescriptions dies. The backup runs every night, exactly as promised, to *a second folder on the same disk*.

*What was the threat?* No hacker. A power strip.

*What if he had made a list with ten risks first?* "The disk fails" would have been on it, with a likelihood of 3 or 4. Every disk fails, the only question is when. The impact for a pharmacy is a 5. It would have been at the top of his list, and a USB disk for a small amount of money would have solved it.

*What if he had tested the backup once?* He would have had to look where it goes. A backup that you have never restored is a hope.

*Why did he buy the camera?* Because thieves are in films, and power strips are not. We fear what we can imagine. A written list protects us from our own imagination.

## Common mistakes

- Listing only hackers. Lost laptops, tired people, fire, water and power cuts belong on the list too.
- "Everything is critical." Then nothing is, and you are back at the beginning.
- Numbers without reasons.
- Forgetting integrity and availability.
- Protecting what is easy to protect, and not what matters.
- Making the list once. New staff, new software and a new building change it.

## Check yourself

1. Explain asset, threat, vulnerability and risk with the example of a bicycle in front of a shop.
2. Give one example each for lost confidentiality, integrity and availability in a school.
3. A backup does not stop ransomware. Why is it still one of the best protections against it?
4. When is "we accept this risk" a good answer, and what must be written down?
5. Two people give the same risk the scores 4 and 15. What do you do?

## Sources

Composed from NIST SP 800-30 Revision 1 (*Guide for Conducting Risk Assessments*), Professor Messer's Security+ lessons on risk analysis, and the OWASP Threat Modeling Cheat Sheet on ranking and answering threats. The scale and all numbers here are teaching examples: write your own with the people concerned.
