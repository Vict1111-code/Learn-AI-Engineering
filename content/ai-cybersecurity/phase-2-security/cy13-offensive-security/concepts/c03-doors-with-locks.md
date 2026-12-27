---
id: c03
title: Doors with locks, how logins are beaten and noticed
minutes: 60
---

## Concept

Most real break-ins are not clever. They are a login. The attacker does not defeat the lock; they use a key that works, because people reuse passwords, because old passwords leak in their millions, and because a login page will usually tell you, politely, whether a password was right. You spent Module 5 making one login strong. This lesson is about the three ways attackers get through logins anyway, and, for each, the one line in the authentication log that gives it away.

The reason this matters for a defender is simple: a correct password is not a trusted event. The question is never only "was the password right?" but "does this pattern of logins look like a person, or like a machine trying keys?" The answer is in the log, if you know the shape to look for.

## Deep dive

Three shapes, three signatures.

**Guessing one account (brute force).** Many passwords tried against one username. The signature: a pile of failures for a single account in a short time. The old repair, locking the account after N failures, has a cost: an attacker can lock out every user on purpose. Better repairs slow the attacker without locking the victim: rate limits, increasing delays, and a second factor.

**One password against everyone (password spraying).** The attacker takes one very common password and tries it against thousands of usernames, one try each. This slips past a per-account lockout, because no single account sees more than one failure. The signature is the opposite of brute force: *one source, many different usernames, few tries each, often at a steady rhythm.* You detect it by grouping failures by source and counting distinct usernames, not tries.

**Keys that already fit (credential stuffing).** The attacker has a list of real email-and-password pairs from some other site's breach, and tries them against yours, betting that people reuse passwords. Many will work on the first try. The signatures: a burst of logins from one source across many accounts with a *high success rate*, logins for one account from two far-apart places within minutes ("impossible travel"), and a flood of traffic from automated clients.

Across all three, the quiet killers are two login habits you must get right, both from Module 5: never tell the visitor *which* of username or password was wrong (the same message either way, and the same time taken), and make a second factor the thing that actually stops a correct-but-stolen password.

## Technical example

A spray detector is just counting, done the right way: group by source, count the *distinct usernames* that source failed against. Harmless, made-up log.

```python
from collections import defaultdict

fails = [
    ("203.0.113.9", "ada"),   ("203.0.113.9", "bola"),  ("203.0.113.9", "chidi"),
    ("203.0.113.9", "deng"),  ("203.0.113.9", "eze"),
    ("198.51.100.4", "ada"),  ("198.51.100.4", "ada"),  ("198.51.100.4", "ada"),
]

users_per_source = defaultdict(set)
for src, user in fails:
    users_per_source[src].add(user)

for src, users in users_per_source.items():
    shape = "spray (many users, one source)" if len(users) >= 5 else "looks like one account"
    print(f"{src}: {len(users)} distinct users -> {shape}")
```

It prints:

```text
203.0.113.9: 5 distinct users -> spray (many users, one source)
198.51.100.4: 1 distinct users -> looks like one account
```

The first source tried five *different* people once each: a spray. The second hammered one account: brute force. Counting tries alone would miss the spray; counting distinct usernames per source catches it. That difference is exercise E03.

## Real-life scenario

A company turns on account lockout after five failed logins, and feels safe. One morning, support is flooded: dozens of staff are locked out, all at once, none of whom mistyped anything. The security log shows one external address that tried the password `Welcome2027!` against four hundred usernames, one try each. No account saw five failures, so lockout never fired, and yet the business is now half-locked-out, because a handful of people really did use that password and the attacker is inside those accounts.

The fix was not a bigger lockout. It was a detection that groups failures by source and alerts on "one source, many usernames", plus a second factor so that even the guessed passwords did not open the door.

*What if the company had required a second factor from the start?* The sprayed passwords would have been correct and still useless, because the attacker had no second factor. The log would still show the spray, now as a curiosity rather than a crisis.

*What if the login page had said "wrong password" for real accounts and "no such user" for the rest?* Then the spray would also have handed the attacker a clean list of every valid username, for free. The same-message, same-time rule is why it did not.

## Common mistakes

- Treating a correct password as a trusted event with no further question.
- Detecting brute force (failures per account) but not spraying (distinct accounts per source).
- Lockout as the only defence, so an attacker can lock out every user on purpose.
- A login that reveals which field was wrong, or answers faster for unknown users, handing out a username list.
- A second factor that can be reset with only the password, so it is not really a second factor.

## Check yourself

1. In one line each, give the log signature of brute force, spraying, and credential stuffing.
2. Why does a per-account lockout fail to catch password spraying?
3. What do you count, and group by, to catch a spray?
4. Why is a second factor the defence that actually stops a correct-but-stolen password?
5. How can a chatty "wrong password / no such user" message help an attacker before they guess anything?

## Sources

Composed from the OWASP Authentication and Credential Stuffing Prevention cheat sheets, the MITRE ATT&CK brute force technique (T1110) and its sub-techniques, and Computerphile's explanation of how weak passwords are cracked.

**Legal practice:** TryHackMe has guided rooms on authentication attacks against targets built for it. Run them there, then write the detection that would have noticed each one.
