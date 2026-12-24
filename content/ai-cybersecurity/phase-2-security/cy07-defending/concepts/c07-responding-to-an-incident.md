---
id: c07
title: Responding to an incident, and writing it down
minutes: 55
---

## Concept

An alert fires at 23:06: "A storage bucket is opened to everybody". What now? In the first hour of an incident, people
make the mistakes that cost the most: they switch the computer off and lose its memory, they delete the strange file
and lose the evidence, they tell everybody by email, on the system the attacker is reading. A plan, written before the
night, prevents this.

The best-known plan is NIST's *Computer Security Incident Handling Guide* (SP 800-61). Its newest revision follows the
NIST Cybersecurity Framework, but the classic steps are still the clearest way to think:

1. **Prepare:** logs, contacts, a copy of this plan on paper, backups that have been restored once.
2. **Detect and analyse:** is it real? How big? Which accounts, which computers, which data?
3. **Contain:** stop it from spreading, now, without destroying evidence.
4. **Eradicate:** remove every way in and every foothold.
5. **Recover:** bring the systems back, and watch them closely.
6. **Learn:** a written report and a meeting, without blame, about what to change.

The output that lasts is the **write-up**: what happened, in order, how it was found, what was done, what is still
unknown, and what will change. It is the document for the owner, the insurer, the lawyer and, often, the authority.

## Deep dive

**Triage: four questions in the first fifteen minutes.**

1. Is it real? Check the event at its source, not only the alert.
2. Is it still happening? A call home *now* is more urgent than a probe yesterday.
3. What can be lost? Prescriptions, money, the till. Name the data, not the server.
4. Who must decide? The owner decides about the business and about telling people. IT decides about cables.

**Contain without destroying.** The order matters:

- Cut the network, but **do not switch off** an infected computer. Its memory holds the running program, its
  connections, sometimes its keys. Switching it off erases them.
- Disable the account's password **and** end its sessions **and** delete the keys it made. Changing only the password
  leaves the attacker's session and the new key working.
- Close what was opened: the public bucket, the open SSH door.
- Write down every step with the time, as you go. In a week, nobody remembers whether the key was deleted at 09:10 or
  at 11:40, and the difference may matter.

**Evidence.** Copy the logs to a safe place before anything else changes, and record a hash of each copy, as you did
in Module 4. A copy whose hash still fits next month is a copy nobody changed.

**Eradicate: rebuild, do not clean.** An attacker with administrator rights on a computer can hide in many places. A
clean image is cheaper than certainty. Then look for the same traces everywhere else: your rules from this module
become the search.

**The timeline is the spine of the report.** It must be in one time zone, in order, with the source of each line. A
few rows say more than a page of prose:

```python
from datetime import datetime, timedelta, timezone

rows = [("web.jsonl", "12/Feb/2027:22:42:18 +0100", "first probe of the shop"),
        ("auth.log", "2027-02-12T22:41:59Z", "tunde's password works from the same address"),
        ("cloud.jsonl", "2027-02-12T23:06:59Z", "kola-prescriptions opened to everybody")]

def utc(source, text):
    if source == "web.jsonl":
        return datetime.strptime(text, "%d/%b/%Y:%H:%M:%S %z").astimezone(timezone.utc)
    return datetime.fromisoformat(text.replace("Z", "+00:00"))

timeline = sorted((utc(s, t), s, what) for s, t, what in rows)
start = timeline[0][0]
for when, source, what in timeline:
    print(when.strftime("%H:%M:%S"), f"+{str(when - start):>8}", f"{source:12}", what)
```

It prints:

```text
21:42:18 + 0:00:00 web.jsonl    first probe of the shop
22:41:59 + 0:59:41 auth.log     tunde's password works from the same address
23:06:59 + 1:24:41 cloud.jsonl  kola-prescriptions opened to everybody
```

Read naively, the probe "happened" at 22:42, after the login. In UTC it came an hour before. The column with the time
since the start is what an owner understands: "one hour and 25 minutes from the first sign to the data".

**What we know, and what we think.** A good write-up separates three kinds of statements, and says which is which:

- *Known:* seen in a log. "33 files were read from 198.51.100.48 between 23:12 and 23:15."
- *Likely:* the best explanation of what was seen. "The password was guessed, because it worked on the first try after
  a spray."
- *Possible:* not excluded. "The attacker may have used the new key; no event shows it."

**Telling people.** Prescriptions are health data. In many countries, including under Nigeria's Data Protection Act
2023 and the European GDPR, a breach of personal data must be reported to the authority within a short time, often 72
hours, and sometimes to the people affected. IT does not decide this alone. The write-up gives the owner and the lawyer
the facts they need: which data, how many people, since when, from where.

## Technical example

A finding in the write-up connects four things: what happened, the evidence, the detection that sees it now, and the
fix. In the project, each finding is a JSON object like this one, so that a program can check that its evidence exists:

```python
import json

finding = {"title": "The prescriptions bucket was opened to everybody and read from outside",
           "tactic": "Exfiltration",
           "evidence": ["ct-e239d3d7", "ct-5b7042df"],
           "detected_by": ["aws_private_bucket_made_public.yml", "aws_anonymous_read_of_prescriptions.yml"],
           "fix": "Close the bucket and switch on Block Public Access for the whole account.",
           "confidence": "known"}
print(json.dumps(finding)[:72] + " ...")
print("fields:", sorted(finding))
```

It prints:

```text
{"title": "The prescriptions bucket was opened to everybody and read fro ...
fields: ['confidence', 'detected_by', 'evidence', 'fix', 'tactic', 'title']
```

## Real-life scenario

On the morning of 13 February, Emeka's first instinct is to switch off the till server and install it again, so that
the shop can open by ten.

*What if he does?* The shop opens. But the memory of the loader is gone, and so is the chance to learn what it did for
four hours. And because nobody looked, the new key for `backup-svc` in the cloud, and the open bucket, stay as they are.
The attacker comes back on Friday, with the key.

*What if he follows the plan?* He pulls the network cable of the till server and leaves it running. He disables
`tunde`'s password, ends his sessions, deletes the new key, closes the bucket, and blocks the beacon name. He copies the
logs and writes their hashes down. Then he calls Mrs. Adeyemi: "Prescriptions were read by an outsider. You must decide
today whether we tell the authority. Here is what I know, and what I do not." The till opens at two in the afternoon,
from a backup that was kept on another computer.

*What if the report blamed Tunde?* People who fear blame hide their mistakes, and the next incident is found later.
Tunde chose a weak password because nothing stopped him. The lesson is the missing second factor, not the person.

## Common mistakes

- Switching off an infected computer, and losing its memory.
- Changing a password, and leaving the sessions and new keys working.
- Cleaning instead of rebuilding.
- Times in different zones in one report.
- Presenting guesses as facts, or the other way round.
- Talking about the incident by email on a system that may be compromised.
- A report that blames a person, and changes nothing.

## Check yourself

1. Why should you cut the network of an infected computer, but not switch it off?
2. Name the three things you must do to an account whose password was stolen.
3. In the example, why does the web server's line move from 22:42 to 21:42?
4. Write one *known*, one *likely* and one *possible* statement about the Kola incident.
5. Who decides whether to report a breach to the authority, and what does that person need from you?

## Sources

Composed from NIST SP 800-61 (Computer Security Incident Handling Guide, revisions 2 and 3), the CISA incident response
playbooks, Nigeria's Data Protection Act 2023 and the GDPR's articles on breach notification, and the SANS incident
handler's handbook.
