---
id: c02
title: Old software
minutes: 60
---

## Concept

You buy a padlock. A year later, the factory writes in the newspaper: "Lock number 4711 can be opened with a paper clip. Please collect a new one, free of charge."

From this day on, there are two kinds of people with lock 4711: those who read the newspaper, and those who will be surprised. **The burglars read it too.** In fact, they read it first.

This is the whole story of security updates. The day when a repair is published is also the day when everybody learns that there is a hole. A computer that worked perfectly on Monday is dangerous on Tuesday, although nobody has touched it.

So the most important protection of a computer is also the most boring one: **know what you have, notice when a repair appears, and install it soon, the most dangerous one first.**

## Deep dive

**The words.** You will meet these five in every report:

| Word | What it is | The question it answers |
| --- | --- | --- |
| **CVE** | a number for one published weakness, such as `CVE-2021-44228` | Are we speaking about the same thing? |
| **CVSS** | 0.0 to 10.0 | How bad *could* it be? |
| **EPSS** | 0 to 1, new every day | How probable is it that somebody uses it in the next 30 days? |
| **KEV** | a public list by the US agency CISA | Is it *really* used by attackers, today? |
| **Advisory** | a message by the maker | Which version has the repair? |

**CVSS is not a to-do list.** It is the number that everybody quotes, and it answers only one question: how severe. The organisation that maintains it says clearly that it should not be used *alone* to judge a risk. Remember Module 4: risk is likelihood *and* impact. CVSS is mostly impact. EPSS and KEV say something about likelihood.

Why does this matter? Because there are far too many. Tens of thousands of new CVEs are published every year. Only a small part of them is ever used by attackers. Whoever repairs "everything above 9.0 first" works very hard, often on the wrong thing.

A simple and good order for a small organisation:

1. **On the KEV list**: within days. Somebody is using it now.
2. **Severe and probable** (high CVSS and high EPSS): within a week.
3. **Severe**: within a month.
4. **The rest**: with the normal monthly update.

And one more question, before all others: **do we have it at all, and can a stranger reach it?** A hole in a program that is not installed is only an interesting article.

**An inventory comes first.** You cannot repair what you do not know. On Ubuntu and Debian:

```bash
# in a real terminal
dpkg-query -W -f '${Package}\t${Version}\n'      # every package and its version
apt list --upgradable                             # what is waiting for you
```

**A trap that costs beginners a whole day.** You read: "OpenSSH before version 9.8 has a hole." Your server says `9.6p1`. Alarm? Perhaps not. Ubuntu usually does not give you the new version, because a new version can also break things. It takes *only the repair*, and builds it into the old version. This is called **backporting**. The number at the front stays, and only the part at the end changes: `1:9.6p1-3ubuntu13.4`. So never compare with the version of the *original maker*. Compare with the version in the advisory of *your distribution* (Ubuntu calls them USN).

**Comparing versions is not comparing texts.** This looks harmless:

```python
print("1.10" > "1.9")
print([1, 10] > [1, 9])
```

It prints:

```text
False
True
```

As text, `1.10` is *smaller* than `1.9`, because the sign `1` comes before `9`. A program with this mistake says "you are safe" for years, and becomes wrong on the day when a number gets two digits. You will write a correct comparison in E02.

**After the update.** Two things are forgotten again and again:

- *The old program is still running.* An update changes the file on the disk. The program in memory is the old one, until it is started again. For the core of the system (the kernel), this means a restart of the whole computer. The file `/var/run/reboot-required` tells you.
- *It worked, but did it work everywhere?* Look at the version afterwards. "I ordered it" is not "it is done".

**And when it breaks something?** That is the honest fear behind most missing updates. The answer is not to wait. The answer is: a backup, a test on a second computer if you have one, a fixed evening each week, and a known way back. More about this in lesson 6.

**Automatic updates.** For a clinic with one server and no computer department, let Ubuntu install its security updates by itself every night (`unattended-upgrades`). Is there a risk that something breaks? Yes, a small one. Compare it with the risk that nobody does it for eight months.

**When there is no repair at all.** Old systems reach their "end of life". After this day, holes are found, published, and never repaired. The choices: replace it, pay for longer support, or put it behind an inner wall where nobody can reach it. "It still works" is not on the list.

## Technical example

Six open weaknesses, and one evening. In which order?

```python
from datetime import date, timedelta

OPEN = [   # invented numbers for invented weaknesses
    {"id": "HC-01", "in": "picture viewer", "cvss": 9.8, "epss": 0.002, "used now": False},
    {"id": "HC-02", "in": "web server",     "cvss": 7.5, "epss": 0.610, "used now": True},
    {"id": "HC-03", "in": "database",       "cvss": 8.8, "epss": 0.240, "used now": False},
    {"id": "HC-04", "in": "text editor",    "cvss": 5.5, "epss": 0.001, "used now": False},
]

def days(weakness):
    if weakness["used now"]:
        return 2
    if weakness["cvss"] >= 7 and weakness["epss"] >= 0.1:
        return 7
    return 30 if weakness["cvss"] >= 7 else 90

published = date(2027, 1, 11)
for w in sorted(OPEN, key=days):
    print(f"{published + timedelta(days(w))}  {w['id']}  {w['in']:<15} severity {w['cvss']}")
```

It prints:

```text
2027-01-13  HC-02  web server      severity 7.5
2027-01-18  HC-03  database        severity 8.8
2027-02-10  HC-01  picture viewer  severity 9.8
2027-04-11  HC-04  text editor     severity 5.5
```

The one with the *smallest* severity among the three high ones is first, and the "9.8" is third. If you had sorted by CVSS, you would have spent the evening on the picture viewer, while somebody walks in through the web server.

*What if the database is not reachable from outside, and only the web server speaks to it?* Then you may give it a little more time. Write down why. *What if you are wrong about "not reachable"?* This is why you scanned it yourself in Module 4.

## Real-life scenario

On 14 March 2017, Microsoft published a repair for a hole in Windows. On 12 May, two months later, a program called *WannaCry* used exactly this hole. It went from computer to computer without any help from people, encrypted the files, and demanded money.

In England, it hit the hospitals. According to the national audit office, at least 80 of 236 hospital groups were disturbed, and thousands of appointments and operations were cancelled. Ambulances had to drive to other cities.

*Was it a secret weapon that nobody could stop?* The hole had once been a secret. But the repair had been free for 59 days.

*What if they had installed it?* For computers with a supported Windows: nothing would have happened. The report says that all organisations that were hit could have done something simple to protect themselves.

*Why did they not do it?* Not because they were stupid. "We cannot restart this computer, it belongs to the X-ray machine." "The maker of the software does not allow it." "I thought the other department does it." These are real reasons. Each of them needs an answer *before* the bad Friday: who decides, on which evening, and what we do with machines that cannot be updated.

*What stopped it?* A young researcher found a mistake in the program itself, a kind of emergency brake, almost by accident. You cannot plan with this kind of luck.

## Common mistakes

- Sorting by CVSS and starting at the top.
- Comparing with the version of the original maker, and not with the one of your distribution.
- Comparing versions as text.
- An update without a restart of the program.
- No list of what you have. "I think we do not use that."
- Forgetting everything that is not a computer: the router, the printer, the camera at the door.
- Never updating, because once, in 2019, an update broke something.

## Check yourself

1. Why does a computer become less secure if nobody touches it?
2. Explain the difference between CVSS, EPSS and KEV with a dangerous dog.
3. Your scanner says "OpenSSH 9.6 is old". Your server has Ubuntu's newest package. Who is right, and how do you find out?
4. Which is newer: `2.4.9` or `2.4.58`? Why does a computer sometimes get this wrong?
5. The X-ray computer may not be updated. Name three things that you can do instead.

## Sources

Composed from the pages of FIRST about CVSS and EPSS, the *Known Exploited Vulnerabilities* catalog by CISA, the Ubuntu security documentation, the Debian manual page `deb-version`, and the report of the UK National Audit Office about WannaCry (2017). All weaknesses with the letters HC are invented.
