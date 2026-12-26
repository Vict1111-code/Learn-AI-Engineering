# Worked examples: five moves, each with the alarm that catches it

Each example is one attacker move seen from the defender's chair. Read the setup, decide what you would look for, then read on. None of these is a recipe; each ends in a detection and a repair.

## Example 1. Scope, the discipline before the skill

**The setup.** Your signed scope lists two hosts and a date range. Mid-test you find a third host on the same server that looks interesting.

**The move, and the stop.** An attacker would look. You do not. The scope is what makes the work legal, and "unknown means stop" is the rule.

```python
from datetime import date

SCOPE = {"app.lab.test", "api.lab.test"}
START, END = date(2027, 1, 10), date(2027, 1, 20)

def allowed(host, today):
    return host in SCOPE and START <= today <= END

today = date(2027, 1, 15)
for host in ["app.lab.test", "mail.lab.test"]:
    print(host, "->", "go" if allowed(host, today) else "STOP")
```

It prints:

```text
app.lab.test -> go
mail.lab.test -> STOP
```

**Real-life scenario.** The third host was the client's payroll system, owned by a different company. *What if you had "just checked"?* Every finding in your report would be worthless, because the client could no longer trust that you stayed inside any line.

## Example 2. Recon, reading the burst

**The setup.** A quiet site's log shows one source asking for many paths in a short time.

**With a finger.** A customer clicks a few real pages. A scanner asks for many, most returning "not found". Count the misses per source.

```python
from collections import Counter

log = [("198.51.100.7", 404), ("198.51.100.7", 404), ("198.51.100.7", 404),
       ("198.51.100.7", 200), ("203.0.113.2", 200)]
misses = Counter(src for src, code in log if code == 404)
for src, n in misses.items():
    print(f"{src}: {n} not-found {'<- scanning' if n >= 3 else ''}".rstrip())
```

It prints:

```text
198.51.100.7: 3 not-found <- scanning
```

**Real-life scenario.** One of the guessed paths was `/backup.zip`, and it existed. *What if nobody counted the misses?* The backup, with every customer in it, would have left quietly, with no login and no trick.

## Example 3. Spraying, counting the right thing

**The setup.** Account lockout is on. Support is suddenly flooded with locked-out staff.

**The move, and the signal.** One password, tried once against hundreds of accounts, never trips a per-account lockout. Group failures by source, count distinct usernames.

```python
from collections import defaultdict

fails = [("a.b.c.d", "ada"), ("a.b.c.d", "bola"), ("a.b.c.d", "chidi"),
         ("a.b.c.d", "deng"), ("a.b.c.d", "eze")]
seen = defaultdict(set)
for src, user in fails:
    seen[src].add(user)
for src, users in seen.items():
    print(f"{src}: {len(users)} distinct users", "-> spray" if len(users) >= 5 else "")
```

It prints:

```text
a.b.c.d: 5 distinct users -> spray
```

**Real-life scenario.** A few staff really had used the sprayed password, so the attacker got in while everyone else was merely locked out. *What if a second factor had been required?* The guessed passwords would have been correct and still useless.

## Example 4. The rule that must not reject

**The setup.** You write a rule to flag SQL-shaped input.

**The trap.** Tighten it to catch more and it flags real names; a detection must raise a hand, never reject a booking.

```python
import re

RULE = re.compile(r"(--|\bUNION\b|\bOR\b\s+\d+\s*=\s*\d+)", re.IGNORECASE)
for value in ["O'Brien", "x' OR 1=1", "Ada"]:
    print(value, "->", "review" if RULE.search(value) else "ok")
```

It prints:

```text
O'Brien -> ok
x' OR 1=1 -> review
Ada -> ok
```

**Real-life scenario.** An earlier version of the rule also flagged the apostrophe, and reception could not book Mrs. O'Brien for a week. *What if the rule had been allowed to reject?* The repair (parameters, from Module 5) is what stops the attack; the rule only tells a human to look.

## Example 5. A report that keeps the secret

**The setup.** Your findings mention a token you captured while testing. The report will be emailed.

**The move.** A report is read by people and stored in inboxes. Secrets do not belong in it. Redact before it leaves.

```python
import re

def redact(text):
    text = re.sub(r"(?i)(password|token)\s*[:=]\s*\S+", r"\1: [redacted]", text)
    return text

print(redact("Logged in with token=abc123 and found the admin page."))
```

It prints:

```text
Logged in with token: [redacted] and found the admin page.
```

**Real-life scenario.** A tester once pasted a live session token into a report that was forwarded to a dozen people. *What if the token had still been valid?* Anyone on the thread could have used it. Redaction is exercise E08, and it is the last thing you do before a report leaves your hands.
