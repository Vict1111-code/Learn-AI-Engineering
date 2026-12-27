---
id: c03
title: Detection rules with Sigma
minutes: 60
---

## Concept

Every log system has its own language for searching: Splunk, Elastic, Microsoft Sentinel, a plain `grep`. A rule
written for one cannot be used in another. So defenders could not share what they learned, and every company wrote
the same rules again.

**Sigma** solves this the way a recipe solves cooking: one description, in YAML, of what to look for, and tools that
translate it for each kitchen. The public SigmaHQ collection has thousands of rules, written and reviewed by
defenders all over the world. When a new attack is described, a Sigma rule for it often appears within days.

A Sigma rule has three important parts:

- `logsource`: which kind of log it is for (`product: windows`, `category: process_creation`).
- `detection`: one or more named **selections**, and a `condition` that combines them.
- Facts for people: `title`, `description`, `level`, `falsepositives`, and `tags` with the ATT&CK technique.

```yaml
title: Shadow copies are deleted
logsource:
  product: windows
  category: process_creation
detection:
  selection:
    Image|endswith: '\vssadmin.exe'
    CommandLine|contains|all:
      - 'delete'
      - 'shadows'
  condition: selection
falsepositives:
  - An administrator who cleans up a full disk by hand
level: critical
tags:
  - attack.impact
  - attack.t1490
```

Read it aloud: "In the list of started programs on Windows, a program whose path ends in `\vssadmin.exe`, with a
command line that contains `delete` and also `shadows`." Anybody can review that sentence, and that is the point.

## Deep dive

**How a selection is read.** These rules are the same in every Sigma tool, and they are what you build in E03:

- Fields in one mapping: **all** must fit (and).
- A list of values for one field: **one** is enough (or). The modifier `|all` turns it into "every one".
- A list of mappings: one mapping is enough (or).
- Values are compared **without capital letters**. `*` stands for any letters.
- Modifiers change how a value is compared: `contains`, `startswith`, `endswith`, `re` and others.

**The condition** combines selections: `selection and not filter`, `1 of selection_*`, `all of them`. A `filter`
selection is how you say "except this ordinary thing". Keep filters narrow: a filter for the user `SYSTEM` would also
hide an attacker who became `SYSTEM`.

**A rule is a test, so test it like code.** A rule has two ways to fail:

- A **false negative**: the attack happens, the rule is silent. You do not notice, because silence looks like peace.
- A **false positive**: the rule fires on ordinary life. You notice, every day, until you stop reading it.

So every rule needs examples of both: logs where it *must* fire, and logs where it must *not*. In the project, the
self-check runs every rule on a night with the attack and on a second night with other names and addresses. Here is the
idea with the small engine from the project folder, written out so that it runs on its own:

```python
import fnmatch

def fits(event, field, pattern):
    return fnmatch.fnmatchcase(str(event.get(field, "")).lower(), pattern.lower())

def rule(event):
    return fits(event, "Image", "*\\vssadmin.exe") and all(fits(event, "CommandLine", f"*{w}*") for w in ("delete", "shadows"))

must_fire = [{"Image": "C:\\Windows\\System32\\VSSADMIN.EXE", "CommandLine": "vssadmin.exe Delete Shadows /All /Quiet"}]
must_not = [{"Image": "C:\\Windows\\System32\\vssadmin.exe", "CommandLine": "vssadmin.exe list shadows"},
            {"Image": "C:\\Windows\\System32\\vssadmin.exe", "CommandLine": "vssadmin.exe create shadow /for=C:"},
            {"Image": "C:\\Tools\\notvssadmin.exe.bak", "CommandLine": "delete shadows"}]

print("misses:", [e["CommandLine"] for e in must_fire if not rule(e)])
print("false alarms:", [e["CommandLine"] for e in must_not if rule(e)])
```

It prints:

```text
misses: []
false alarms: []
```

Change `"*\\vssadmin.exe"` to `"*vssadmin*"` and run it again: the third ordinary event becomes a false alarm. Every
`*` you add is a question: what else could fit here?

**What Sigma cannot do.** A Sigma rule looks at **one event at a time**. It cannot say "five names from one address in
30 minutes" or "calls at a steady rhythm", and it cannot compare two fields of the same event ("a key for somebody
else"). For counting and comparing, you write a hunt in a program (E02, E04, E06), or use the correlation rules of
newer Sigma versions where your tool supports them. Knowing which question belongs where is half of detection.

**Levels mean something.** `critical` should wake somebody up at night. If a rule fires once a week on ordinary work,
it is `medium` at most, however dangerous the attack sounds. A level is a promise about how sure you are.

## Technical example

The same ideas work for any log in the lab, also the cloud's. Fields with dots look inside nested data, as Sigma does
for JSON logs. This rule finds an anonymous read of the prescriptions:

```python
event = {"eventName": "GetObject", "userIdentity": {"type": "AWSAccount", "principalId": "ANONYMOUS_PRINCIPAL"},
         "requestParameters": {"bucketName": "kola-prescriptions", "key": "2027/02/rx-4471.pdf"}}

def field(event, name):
    for part in name.split("."):
        event = event.get(part) if isinstance(event, dict) else None
    return event

selection = {"eventName": "GetObject", "userIdentity.principalId": "ANONYMOUS_PRINCIPAL",
             "requestParameters.bucketName": "kola-prescriptions"}
print(all(str(field(event, k)).lower() == v.lower() for k, v in selection.items()))
```

It prints:

```text
True
```

In the project, you write it as a `.yml` file, and `engines.py` reads it exactly this way. The same file works with
`sigma-cli` and a real backend later, because it is written in the real syntax.

## Real-life scenario

Emeka finds a Sigma rule on the internet: "Suspicious scheduled task creation". He installs it, and on the first day it
fires 31 times. All are the till software, which creates its daily update task at every start. On day three, he turns
the rule off.

*What if he had tested it on one ordinary day first?* He would have seen the 31 alarms before they reached his phone,
and narrowed the rule: a task that starts something from a user's **Temp folder**. The till's task starts from
`Program Files`. The attacker's starts from `C:\Users\tunde\AppData\Local\Temp`.

*What if he had added a filter for the user `SYSTEM` instead?* The alarms would stop. And an attacker who reached
`SYSTEM` would never be seen. A filter should describe the ordinary thing as exactly as the rule describes the attack.

*What if the rule had a test with the attack in it?* The next person who "improves" the rule cannot break it without
seeing a red line. Rules are code. Code without tests rots.

## Common mistakes

- Wildcards everywhere: `*vssadmin*` also fits `notvssadmin.exe.bak`.
- A list of values where all were meant. Use `|all`.
- Filters that hide too much: a user, a whole folder, a whole computer.
- No false positives written down. The next person does not know what is normal.
- Trying to count or compare in Sigma. That is a hunt's work.
- Levels that are all `critical`. Then none of them is.

## Check yourself

1. Read the rule above aloud in one sentence, without the word "selection".
2. What is the difference between `CommandLine|contains: [delete, shadows]` and `CommandLine|contains|all: [delete, shadows]`?
3. Why is a rule that never fires not proof that the rule works?
4. Name a question that Sigma cannot answer about one event, and where you would answer it instead.
5. Your rule has a false positive every Sunday from the backup. What do you write, and where?

## Sources

Composed from the Sigma specification and rule guide on sigmahq.io, the public SigmaHQ rule repository, and MITRE
ATT&CK T1490 (Inhibit System Recovery) and T1053.005 (Scheduled Task).
