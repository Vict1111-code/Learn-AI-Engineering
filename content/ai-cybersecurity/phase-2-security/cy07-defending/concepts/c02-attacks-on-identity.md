---
id: c02
title: Attacks on identity, and the login log
minutes: 55
---

## Concept

Most break-ins today do not break anything. The attacker **logs in**. With a real name and a real password, every door
opens politely, and the computer writes "Accepted" in its log as it does a thousand times a day. Reports from
incident responders put stolen or guessed credentials at or near the top of the ways in, year after year.

There are a few ways to get a password without the owner:

- **Brute force:** many passwords against one account. Loud, and stopped by a lockout after a few tries.
- **Password spraying:** *one* common password against *many* accounts, slowly, so that no account is ever locked.
  In a company of 200 people, somebody has chosen `Summer2026!`.
- **Credential stuffing:** pairs of name and password that leaked from another website are tried here. It works
  because people use one password everywhere.
- **Phishing:** a page that looks like the real sign-in page. The person types the password themselves.
- **MFA fatigue:** the attacker has the password, and sends the second-factor prompt again and again at 2 in the
  morning, until a tired person presses "Approve".
- **Token theft:** after a sign-in, the browser holds a token. Malware that copies it needs neither the password nor the
  second factor, until the token ends.

For each of these, you will learn what it looks like in the log, and what stops it.

## Deep dive

**Fingerprints in the log.** One failed login says nothing: people mistype. The pattern says everything, and the
pattern is always about *counting the right thing*.

| Attack | Count this | Typical picture |
| --- | --- | --- |
| Brute force | failures per account | 60 failures for `root` in 2 minutes, from one address |
| Spraying | different accounts per address | 13 names, one try each, one a minute |
| Stuffing | different accounts, many addresses | hundreds of pairs, each tried once, from a botnet |
| MFA fatigue | second-factor prompts per account | 25 prompts in 10 minutes, then one approval |
| Token theft | a session that moves | the same session from Lagos and, 10 minutes later, from another country |

And the most important line of all: **a success after the pattern**. A spray that fails is noise from the internet. A
spray followed by `Accepted` from the same address is an incident.

Let us count both ways on a small piece of the lab log:

```python
from collections import defaultdict

log = [("192.0.2.9", "root")] * 8 + [("198.51.100.48", u) for u in ["bayo", "admin", "segun", "test", "amaka", "emeka"]]

per_address_failures = defaultdict(int)
per_address_names = defaultdict(set)
for ip, user in log:
    per_address_failures[ip] += 1
    per_address_names[ip].add(user)

for ip in per_address_failures:
    print(f"{ip:15} failures: {per_address_failures[ip]}  different names: {len(per_address_names[ip])}")
```

It prints:

```text
192.0.2.9       failures: 8  different names: 1
198.51.100.48   failures: 6  different names: 6
```

Counted by failures, the scanner looks worse. Counted by names, the spray stands out. Choose the count that the attack
*cannot avoid*: a spray must touch many names, or it is not a spray.

**The time window.** "Five names" means nothing without "in how long". A spray that tries one name every two minutes
reaches five names in ten minutes. A window that slides (any 30 minutes, not only 22:00 to 22:30) catches it even when
it crosses the half hour.

**Fixes that work, in order of strength:**

1. **A second factor for everybody**, and the strongest kind where possible: a security key or passkey, which a
   phishing page cannot use. A guessed password is then not enough. This one change ends most of these attacks.
2. **Fewer doors.** Allow SSH and remote desktop only from the office network or a VPN. A door that the internet cannot
   reach cannot be sprayed.
3. **Bad passwords refused.** Check new passwords against lists of leaked and common ones. NIST's guidance says
   exactly this, and also: no forced changes every 90 days, which only produce `Summer2026!`, `Autumn2026!`.
4. **Slow down and lock out**, per account *and* per address, with care: a lockout per account lets an attacker lock
   out the whole company on purpose.
5. **Number matching** for push prompts (the person types the number shown on the screen), and a limit on prompts, so
   that MFA fatigue does not work.
6. **Short sessions and alerts on sessions that move**, against token theft.

## Technical example

Here is the core of the spraying hunt from E02, on a few lines. It also asks the important question: did a name work
afterwards, from the same address?

```python
events = [
    ("22:23", "198.51.100.48", "backup", False), ("22:25", "198.51.100.48", "bayo", False),
    ("22:27", "198.51.100.48", "segun", False), ("22:29", "198.51.100.48", "admin", False),
    ("22:31", "198.51.100.48", "amaka", False), ("22:41", "198.51.100.48", "tunde", True),
    ("22:45", "10.20.0.23", "amaka", False), ("22:45", "10.20.0.23", "amaka", True),
]

names = {}
for time, ip, user, ok in events:
    if not ok:
        names.setdefault(ip, set()).add(user)

for ip, tried in names.items():
    if len(tried) >= 5:
        worked = [user for _, i, user, ok in events if ok and i == ip]
        print(f"{ip} tried {len(tried)} names, and then logged in as {worked}")
```

It prints:

```text
198.51.100.48 tried 5 names, and then logged in as ['tunde']
```

Amaka's typo stays silent. The address that tried five names, and then got in, is the one to act on: disable `tunde`'s
password, end his sessions, and find out what that session did next.

## Real-life scenario

In the lab, jump-01 accepts SSH with passwords from the whole internet. Between 22:23 and 22:41, one address tries 13
names. Six of them do not even exist (`admin`, `test`, `postgres`). The fourteenth try, `tunde`, works. Eleven minutes
later, the same address signs in to the cloud console as `tunde`, and the cloud writes `MFAUsed: No`.

*What if jump-01 accepted SSH only from the office?* The spray would never reach it. This fix costs one line in a
firewall.

*What if `tunde` had a second factor in the cloud?* His password would still be known, but the console would ask for
something that the attacker does not have. The worst part of the night, the prescriptions, would not have happened.

*What if Emeka had a lockout after 5 failures per account?* The spray would not even notice it: every account got one
try. Lockouts stop brute force, not spraying. That is why the count per address matters.

*What if the alert said only "13 failures"?* Nobody acts on 13 failures. "One address tried 13 names, then logged in
as tunde" is an alert that a tired person understands at 23:00.

## Common mistakes

- Counting failures instead of different names.
- Fixed windows that a slow spray crosses.
- An alert on failures, but not on the success that follows them.
- A lockout per account as the only defence. It does nothing against spraying, and it can be used to lock everybody out.
- A second factor "for admins only". The attacker picks the account without one.
- Forcing new passwords every quarter. People add a number, and the list of guesses grows by one.

## Check yourself

1. What is the difference between brute force and password spraying, in what you count?
2. Why is "a success after the failures" more important than the failures?
3. A spray tries one name every 7 minutes. With a fixed window of 30 minutes and a limit of 5 names, can it pass
   unseen? With a sliding window?
4. Why does a security key stop phishing, while a code from an app does not always?
5. Name two signs of MFA fatigue in a log.

## Sources

Composed from MITRE ATT&CK T1110 (Brute Force) and T1621 (Multi-Factor Authentication Request Generation), NIST SP
800-63B on memorised secrets, the CISA guidance on phishing-resistant MFA, and the OpenSSH documentation of sshd's log.
