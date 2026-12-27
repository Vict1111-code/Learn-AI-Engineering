# Project: One target, start to finish

## The real problem

A company wants to know whether an application can be broken into before a criminal finds out the hard way. They cannot hand a stranger the keys and hope. They hire someone who will agree a line in writing, stay inside it, find what is wrong, and leave behind two things: a report a manager can act on, and a set of alarms so the next attempt is noticed. That person is rare, and well paid. This project is one full run of that job, on a target you own.

## The rules, before anything else

**You test only a target you own or have written permission for.** The right targets are: a vulnerable app you run on your own machine (OWASP Juice Shop is ideal), or one of the free legal laboratories linked in this module (PortSwigger Web Security Academy, TryHackMe, Hack The Box), where permission for their own targets is already granted. Never a public site, never someone else's system, never an address you were not given. If you are not sure a target is yours, it is not. Stop.

**Nothing in your submission is an attack recipe.** You describe *what* is wrong and *why it matters*, not a step-by-step method to exploit it. A finding says "the search builds SQL from user input (injection, ATT&CK T1190); an attacker could read other patients' records; here is the detection and the fix" — not the payload. This is how real reports are written, so that they help the defender and not the next attacker.

## What you hand in

A folder `cy07-assessment` in your solutions repo, with:

```text
SCOPE.md         the target, the dates, the methods allowed, what is out of bounds, and your statement that you own it or have permission
RECON.md         what you learned about the target before and while touching it, and what it looked like from the defender's side
findings.json    your findings as data (see the shape below), worst first
report.md        the report for a non-expert: answer first, three worst things in plain words, proof vs suspicion separated, no secrets
detections.md    for each finding, a detection rule (a Sigma-style rule, or a short matcher like E05) and the log signal it watches
REPAIR.md        for each finding, the repair, aimed at the cause (closed by default, two channels, least privilege), not the symptom
```

Each finding in `findings.json` is an object:

```json
{
  "id": "F1",
  "title": "Search builds SQL from user input",
  "attack_id": "T1190",
  "severity": "high",
  "proven": true,
  "where": "search box on the bookings page",
  "impact": "an attacker could read bookings that are not theirs",
  "detection": "D1",
  "repair": "R1"
}
```

`attack_id` is the MITRE ATT&CK (or OWASP) identifier. `proven` is `true` only if you saw it yourself in your own lab; `false` means you suspect it but did not confirm it. `detection` and `repair` point to entries in your two files.

## How to work

1. Write `SCOPE.md` first and do not act outside it.
2. Recon: what is public, what is exposed, what version answers. Note what each step looked like in the logs.
3. Findings: the worst first. Map each to ATT&CK. Be honest about proven versus suspected.
4. For every finding, a detection and a repair. A finding with neither is half a job.
5. The report last: answer in the first sentence, the three worst things as they affect the business, who could have reached the target, and not one secret in it.

## Check yourself before you submit

Run `self_check.py` on your folder. It is not a grader; it catches the obvious misses: a missing file, a finding with no ATT&CK id or no detection, a secret left in a committed file, a finding marked proven with no evidence noted. Green from it is the floor, not the ceiling.

**Note.** The target, its people and its weaknesses are a lab. Keep its data out of your report, and keep any secret you capture out of every file you commit.
