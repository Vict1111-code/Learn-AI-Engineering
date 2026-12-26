---
id: c02
title: Looking before touching, and what it looks like from the other side
minutes: 50
---

## Concept

Before an attacker tries a single door, they learn the building. Which names point to the company? Which servers answer? What software, what versions, which pages exist, which email addresses? This stage is called **reconnaissance**, and most of it uses nothing but public information: search engines, certificate records, the site's own pages, job adverts that name the tools the company uses. It is quiet, it is legal when it stays on public sources, and it is where a good attacker spends most of their time.

The defender's half of this lesson is the important one for you: **recon is visible**. The moment an attacker stops reading public records and starts touching your systems, their curiosity leaves a trace. One address asking for a hundred page names in a minute, most of which do not exist, is not a customer. Learning to read that trace is a skill you will use for the rest of this module.

## Deep dive

Recon comes in two kinds, and the line between them matters.

**Passive.** Reading what is already public, without touching the target at all: search results, public certificate logs, DNS records, the company's own website, social media. The target cannot see this, because you never knock on their door. It is the safest and often the most productive.

**Active.** Touching the target to learn about it: asking which network ports answer (you built a scanner for this in Module 4), requesting pages to see which exist, reading the version banners that services announce. This *is* visible, and in a real engagement it is only done inside scope.

From the defender's seat, active recon has a signature. A human browsing clicks a few real pages, with pauses, and a normal browser's fingerprint. A scanner asks for many paths quickly, many of which return "not found", often with a tool's default fingerprint. The single most useful signal is a burst of 404s (page-not-found) from one source in a short window: somebody is guessing at page names.

The repair is rarely to block, because blocking teaches the attacker what trips the alarm. The repair is to **see**: log every request with its source, time, path and result code, and have a rule that notices the burst. Then a human decides.

## Technical example

Here is the defender's view in code: count the "not found" results from each source, and name the one that is clearly scanning. The log is made up and harmless.

```python
from collections import Counter

log = [
    ("203.0.113.9", "/",          200),
    ("203.0.113.9", "/about",     200),
    ("198.51.100.7", "/admin",    404),
    ("198.51.100.7", "/backup",   404),
    ("198.51.100.7", "/.git",     404),
    ("198.51.100.7", "/config",   404),
    ("198.51.100.7", "/login",    200),
]

misses = Counter(src for src, path, code in log if code == 404)
for src, n in misses.most_common():
    flag = "  <- looks like scanning" if n >= 3 else ""
    print(f"{src}: {n} not-found{flag}")
```

It prints:

```text
198.51.100.7: 4 not-found  <- looks like scanning
```

Four misses from one source, against one real page, is the shape of somebody guessing at hidden paths. A customer does not do that. This counting is the heart of exercise E02.

## Real-life scenario

A charity's site is small and quiet. One Tuesday its logs show a single address asking, over ninety seconds, for `/wp-admin`, `/.env`, `/backup.zip`, `/old`, `/test`, and forty more. Every one returns "not found". The charity does not even run the software most of those paths belong to.

The volunteer who looks after the site has a rule that emails them when one source collects more than ten "not found" results in a minute. They read the list, recognise an automated scan, and check that none of the guessed paths actually exists. None does. They note the address and move on. Nothing was breached, because there was nothing at those paths, but now they know somebody is looking.

*What if there had been a `/backup.zip`?* The scan would have found it, and a database of the charity's donors could have walked out the door, with no login and no clever trick. Recon finds the door somebody forgot to lock.

*What if the volunteer had blocked the address instead of logging it?* The attacker would simply change address and learn that the fast scan is noticed, so the next one would be slow. Seeing quietly is usually worth more than blocking loudly.

## Common mistakes

- Thinking recon is harmless noise. It is the map the whole attack is drawn on.
- Logging requests but never the result code, so a burst of 404s is invisible.
- Blocking the first scanner you see, and teaching the next one to go slow.
- Leaving a forgotten file (`/backup.zip`, `/.env`, `/.git`) where a scan can reach it. Recon's best finding is your mistake.
- Treating a slow, spread-out scan as safe. Patience is a technique, not an accident.

## Real-life scenario: the quiet version

*What if the scan were one request every ten minutes, from a different address each time?* Then the per-minute rule never fires. This is why detection is layered: a second rule that looks at "not found" results across a whole day, grouped by the path guessed rather than the source, catches the patient scan that the fast rule misses.

## Check yourself

1. Give one example each of passive and active recon, and say which the target can see.
2. Why is a burst of "not found" results the clearest sign of scanning?
3. Why is "see and log" usually a better first response than "block"?
4. What forgotten file would turn a harmless scan into a real breach?
5. How does a patient attacker defeat a per-minute rule, and what second rule catches them?

## Sources

Composed from the OWASP Web Security Testing Guide (information gathering), NIST SP 800-115, and the MITRE ATT&CK reconnaissance tactic.

**Legal practice:** TryHackMe's free rooms walk you through active recon on targets made for it. Do it there, then come back and write the rule that would have noticed you.
