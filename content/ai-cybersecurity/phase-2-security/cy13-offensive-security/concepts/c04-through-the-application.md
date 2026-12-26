---
id: c04
title: Through the application, the same weaknesses, now from the attacker's side
minutes: 60
---

## Concept

In Module 5 you read a website as a reviewer and repaired its weaknesses. This lesson looks at the same weaknesses from the other side: not *how do I fix this?* but *what would an attacker try here, and what trace would it leave?* The point is not to collect attack recipes. It is to understand the attacker's intent well enough that you can write a rule which fires when somebody attempts it, and so that your repair closes the real cause and not just the one example.

The through-line is the one you already know: a weakness is a place where **data the attacker controls reaches something powerful** — a database, the page, a file path, another server, an access decision. The attacker's whole job is to find those places. The defender's job is to make sure that at every such place the data stays data, and that an attempt to make it do more is both prevented and noticed.

## Deep dive

A quick tour of the classes you will map and detect. For each, the attacker's goal and the defender's signal.

**Injection** (SQL, commands, templates). Goal: make their text become part of an instruction. Signal: inputs containing the grammar of the target language where only a value belongs — a stray quote, a comment marker, a semicolon, SQL keywords in a name field. Repair (from Module 5): two channels, parameters and allow-lists, so the data never reaches the instruction.

**Broken access control.** Goal: open a door that should be shut — read order #124 by changing the number in the URL, reach an admin page directly. Signal: one account touching many different record IDs, requests to privileged paths from non-privileged sessions, a spike of "403 Forbidden". Repair: check every request against a single rule, closed by default.

**Server-side request forgery (SSRF).** Goal: make *your server* fetch a URL of the attacker's choosing, often an internal address the attacker cannot reach directly. Signal: your server making outbound requests to internal or unusual addresses, triggered by a user-supplied URL. Repair: never fetch a user-supplied address without an allow-list of where you are willing to go.

**Known weaknesses in old software.** Goal: use a published weakness in a version you are still running. Signal: version banners that match an advisory; the exact request shapes from public write-ups. Repair: patch, and in the meantime, detect the known request shape.

The habit that ties them together: name each finding with its MITRE ATT&CK or OWASP identifier, so your detection and your repair both point at the same, well-documented thing.

## Technical example

A detection rule, in its simplest form, is a pattern plus a meaning. Here is a tiny matcher: it flags a value that carries the grammar of SQL where only a value belongs. It judges *the input*, so it needs no database and runs nowhere near one. The strings are harmless.

```python
import re

SUSPICIOUS = re.compile(r"(--|;|\bUNION\b|\bOR\b\s+\d+\s*=\s*\d+)", re.IGNORECASE)

def looks_like_injection(value):
    return "review" if SUSPICIOUS.search(value) else "ok"

for value in ["Ada Lovelace", "x' OR 1=1 --", "1; DROP TABLE t", "Ngozi"]:
    print(value, "->", looks_like_injection(value))
```

It prints:

```text
Ada Lovelace -> ok
x' OR 1=1 -- -> review
1; DROP TABLE t -> review
Ngozi -> ok
```

Now the hard part, which no pattern can fix for you. Tighten the rule to also flag a lone apostrophe and it will catch more attacks, but it will also flag `O'Brien`, `D'Angelo` and every other ordinary name with a quote in it. Loosen it and you miss real attempts. **A detection rule is not a repair.** It raises a hand so a human looks; it must never, by itself, reject Mr. O'Brien's booking. The repair is still parameters, from Module 5; the rule only tells you someone is trying. Exercise E05 builds a matcher like this and makes you sit with exactly that trade-off.

## Real-life scenario

A team adds a feature: paste a link to your profile picture, and the server fetches it for you. Weeks later, their cloud bill and logs show the server quietly fetching an internal address that returns the cloud account's own access keys. Someone had pasted that internal address as their "profile picture", and the server, trusting the URL, fetched it. This is SSRF, and it needed no password and no injection — only a server willing to fetch any address a user named.

The repair was an allow-list: the server will fetch an image only from a short list of approved hosts, and nothing else. The detection, added the same day, was a rule that alerts when the image-fetcher makes a request to any internal or non-approved address.

*What if they had only blocked that one internal address?* The next attacker names a different internal address, and the door is open again. The repair must be the allow-list — say where you *will* go — not a list of places you will not.

*What if nobody watched the server's outbound requests at all?* Then the only sign would have been the bill, weeks later, long after the keys were gone. You cannot detect what you do not log.

## Common mistakes

- Collecting attack strings as a block-list. There is always one more spelling; the repair belongs at the sink, not in a filter of bad words.
- Letting a detection rule *reject* instead of *flag*, so Mr. O'Brien cannot book a room.
- Fixing the one reported URL or parameter and not its siblings elsewhere in the code.
- Blocking a single bad address for SSRF instead of allow-listing the few good ones.
- Not logging the server's own outbound requests, so SSRF is invisible.

## Check yourself

1. State the one sentence that ties injection, access control and SSRF together.
2. Why is a detection rule that flags an apostrophe a poor *repair*, and what is it good for?
3. For SSRF, why must the fix be an allow-list of destinations rather than a block-list?
4. Give one log signal each for broken access control and for SSRF.
5. Why does naming a finding with an ATT&CK or OWASP identifier help the person who has to fix it?

## Sources

Composed from the OWASP Top 10 (2025), the OWASP Web Security Testing Guide, the relevant OWASP cheat sheets (SQL injection, access control, SSRF), and the MITRE ATT&CK techniques for exploitation of public-facing applications.

**Legal practice:** PortSwigger's Web Security Academy has free, legal labs for every weakness above. Run each there, then return and write the rule that would have fired.
