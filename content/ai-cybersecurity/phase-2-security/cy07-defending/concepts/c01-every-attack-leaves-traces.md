---
id: c01
title: Every attack leaves traces
minutes: 50
---

## Concept

A burglar can wear gloves, but he cannot walk through a house without moving the air. He opens a door, the door
sensor notices. He takes the stairs, the camera on the stairs sees a shape. Each trace alone says little. Together,
in the right order, they tell the story.

Attacks on computers are the same. To steal prescriptions from a pharmacy, somebody must *get in* (a password, a weak
website, a poisoned file), *stay in* (something that survives a restart), *reach out* (talk to their own computer) and
*act* (copy, lock or delete). Every one of these steps is an action that a computer writes down somewhere: a login
log, a list of started programs, the network sensor, the cloud's own diary.

This module is about the defender's side of that story. You learn how real attacks work **as an idea**, which traces
each step leaves, how to write rules that recognise those traces, and what to do when they fire. You will not write
attacks. You do not need to: a doctor recognises an illness by its signs, and does not have to cause it.

The common language for the steps is **MITRE ATT&CK**, a free public catalogue of what attackers do, built from real
incidents. It sorts actions into *tactics*, which are the attacker's goals (Initial Access, Persistence, Command and
Control, Exfiltration, Impact, and nine others), and *techniques*, which are the ways to reach them. "Password
spraying" is technique T1110.003, under the tactic Credential Access. When your rule says `attack.t1110.003`, every
defender in the world knows what you mean.

## Deep dive

**Indicators and behaviours.** There are two kinds of things you can look for.

- An **indicator** is a fact of one attack: an address, a domain name, the hash of a file. It is precise, and easy to
  use. It is also easy to change. The attacker rents a new address for a few dollars.
- A **behaviour** is what the attack *has to do*: delete the backups before it locks the files, start a program from a
  folder where real programs never live, call home at a steady rhythm. To change a behaviour, the attacker must change
  how the attack works. That is expensive.

David Bianco drew this as the **Pyramid of Pain**: hashes at the bottom (trivial for the attacker to change), then
addresses, domain names, traces in the network and on the computer, tools, and at the top the attacker's way of
working. The higher your detection sits, the more it hurts the attacker. In the project you will write both kinds,
and the self-check will test them on a second night with other addresses. Your indicator rules will be silent there.
Your behaviour rules must not be.

```python
night_1 = {"address": "198.51.100.48", "beacon_name": "cdn-upd4te.test", "deletes_backups_first": True}
night_2 = {"address": "203.0.113.161", "beacon_name": "cdnsync-edge.example", "deletes_backups_first": True}

rules = {"indicator: the address": lambda n: n["address"] == "198.51.100.48",
         "indicator: the name": lambda n: n["beacon_name"] == "cdn-upd4te.test",
         "behaviour: backups deleted first": lambda n: n["deletes_backups_first"]}

for name, rule in rules.items():
    print(f"{name:34} night 1: {rule(night_1)!s:5}  night 2: {rule(night_2)}")
```

It prints:

```text
indicator: the address             night 1: True   night 2: False
indicator: the name                night 1: True   night 2: False
behaviour: backups deleted first   night 1: True   night 2: True
```

**Where the traces are.** A defender's first question is always: which log would have seen this step?

| Step | Example | Where it is written |
| --- | --- | --- |
| Get in | a guessed password | the login log (`auth.log`, Windows event 4625 and 4624, the cloud's `ConsoleLogin`) |
| Stay in | a scheduled task | the list of started programs (Sysmon event 1, Windows event 4698) |
| Reach out | a call home every 45 seconds | the network sensor, DNS, the firewall |
| Act | backups deleted, files locked | started programs, file changes, the cloud's diary |

If a step is written nowhere, no rule can see it. So the first job of a defender is often boring: switch on the logs,
keep them somewhere the attacker cannot delete them, and make sure that every computer uses the same clock.

**Alerts and hunts.** A **detection rule** watches for one pattern and raises an alert, every hour of every day. A
**hunt** is a question that a person asks on purpose: "Did any computer call one name at a steady rhythm this week?"
Hunts find what no rule was written for, and a good hunt becomes the next rule.

## Technical example

A trace is only useful if you can tell it from ordinary life. Here are three program starts from the till server.
Which one would you look at?

```python
starts = [
    {"user": "SYSTEM", "image": r"C:\Program Files\SafeBackup\agent.exe", "command": "agent.exe --nightly"},
    {"user": "SYSTEM", "image": r"C:\Windows\System32\vssadmin.exe", "command": "vssadmin.exe list shadows"},
    {"user": "tunde", "image": r"C:\Windows\System32\vssadmin.exe", "command": "vssadmin.exe delete shadows /all /quiet"},
]

for s in starts:
    odd = s["image"].lower().endswith("vssadmin.exe") and "delete" in s["command"].lower()
    print(f"{s['user']:7} {s['command']:42} {'LOOK AT THIS' if odd else ''}")
```

It prints:

```text
SYSTEM  agent.exe --nightly
SYSTEM  vssadmin.exe list shadows
tunde   vssadmin.exe delete shadows /all /quiet    LOOK AT THIS
```

The program `vssadmin` manages Windows *shadow copies*, the automatic copies of yesterday's files. The backup agent
uses it every night to *list* them. Ransomware uses it to *delete* them, a minute before it locks the files, so that
nobody can go back. The program is the same. The behaviour is not. A rule that only looks at the name of the program
fires every night, and a rule that fires every night is soon ignored.

## Real-life scenario

Kola Pharmacy has three branches in Lagos. On the morning of 13 February, the till in the main branch cannot open its
price list. Every file on the till server ends in `.locked`. The owner, Mrs. Adeyemi, calls Emeka from IT.

Emeka has logs from the whole night: logins, programs, network, cloud. Nobody has ever read them. In this module, you
read them for him. You will find that the attack began eight hours earlier, with a quiet password guess, and that
every step left a trace.

*What if the logs had been kept on the till server itself?* The attacker, who could delete the backups, could delete
the logs too. Logs belong on another computer, where the people who are watched cannot change them.

*What if Emeka had a rule only for the address of the attacker?* It would fire once, today, and never again. The next
attack comes from another address, with the same steps.

*What if somebody had looked at the logs at 22:52, when the cloud console was opened without a second factor?* The
night would have ended there. The aim of detection is not to explain the morning. It is to shorten the night.

## Common mistakes

- Collecting logs and never looking at them. A log nobody reads is a diary, not an alarm.
- Rules only for indicators. They feel productive and expire in a week.
- Rules that fire every day. After two weeks, nobody reads them, and the real alert drowns.
- Clocks that disagree. Two computers, five minutes apart, and the story is told in the wrong order.
- Thinking that defenders must be able to attack. They must be able to *recognise*. That is a different skill, and
  just as deep.

## Check yourself

1. Explain the difference between an indicator and a behaviour, with one example of each from a ransomware attack.
2. Why does a behaviour sit higher on the Pyramid of Pain than a domain name?
3. Name the log that would see a guessed password, and the one that would see a scheduled task.
4. A rule fires 40 times a day, and every time it is the backup software. What two things can you change?
5. What is the difference between a detection rule and a hunt?

## Sources

Composed from MITRE ATT&CK (attack.mitre.org), David Bianco's article "The Pyramid of Pain", NIST SP 800-92 on log
management, and the Microsoft documentation of `vssadmin` and Sysmon.
