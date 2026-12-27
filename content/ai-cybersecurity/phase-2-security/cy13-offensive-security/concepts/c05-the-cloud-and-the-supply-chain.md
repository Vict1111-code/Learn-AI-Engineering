---
id: c05
title: The cloud and the supply chain, the ways in that need no payload
minutes: 55
---

## Concept

Two of the most common break-ins of the last few years used no clever attack at all. In the first, a company left a cloud storage bucket readable by the whole internet, and someone simply listed it and downloaded the files. In the second, a company shipped a library it had never looked inside, and that library had a known weakness, or had been tampered with before they installed it. Neither needed a password to guess or an input to twist. One needed a setting left open; the other needed trust given without checking.

For a defender these two are a gift, because both are found by *looking*, not by waiting to be attacked. A setting is either open or closed, and you can read it. A dependency is either a known-good version or a known-bad one, and you can check it against a public list. This lesson is about seeing your own systems the way an attacker does — as a list of settings and a list of other people's code — and about the checks that catch the open door and the bad library before anyone else does.

## Deep dive

**Cloud misconfiguration.** A cloud account is a vast board of switches: who can read this storage, which ports this machine answers on, which role may do what, whether logging is on. Attackers scan for the switches left in the wrong position, because it is cheap and it works. The famous ones: storage open to the public, a database reachable from the whole internet, an access role that can do far more than its job needs, and audit logging switched off so nothing is recorded.

The defender's move is to compare the live settings against a known-good standard. Public **CIS Benchmarks** describe, switch by switch, how an account should be set. A check reads the settings and reports every one that differs. The repair is almost always to close the switch, and to turn on logging so the next change is recorded. Note the one setting you never touch to make life easier: audit logging. Turning it off blinds everyone, including the people who would catch an attacker, so it stays on.

**Supply chain.** Your application is mostly other people's code: the libraries you install. Two dangers. The library has a *known* weakness, published with an identifier, and you are running the version it affects. Or the library was *tampered with* — a popular package taken over, or a near-identical name published to catch a typo ("typosquatting"), so that installing it runs the attacker's code on your machine.

The defender's move: keep an exact list of every dependency and its version (a lockfile), and check that list against public advisory databases. Tools like OWASP Dependency-Check do this. Pin exact versions, so you know what you are shipping, and review what a new or updated dependency actually does before you trust it. The repair for a known-bad version is to upgrade; the detection is the check that fails the build when a shipped version matches an advisory.

## Technical example

A supply-chain check is a comparison: your versions against a list of known-bad ones. No network, made-up advisories.

```python
INSTALLED = {"flask": "3.1.0", "requests": "2.31.0", "leftpad": "1.0.0"}
ADVISORIES = {
    ("requests", "2.31.0"): "CVE-2099-0001 (made up): leaks headers on redirect",
    ("leftpad", "1.0.0"):    "ADVISORY-made-up: package was taken over, remove it",
}

bad = 0
for name, version in sorted(INSTALLED.items()):
    note = ADVISORIES.get((name, version))
    if note:
        bad += 1
        print(f"FAIL {name} {version}: {note}")
    else:
        print(f"ok   {name} {version}")
print(f"{bad} dependency problems")
```

It prints:

```text
ok   flask 3.1.0
FAIL leftpad 1.0.0: ADVISORY-made-up: package was taken over, remove it
FAIL requests 2.31.0: CVE-2099-0001 (made up): leaks headers on redirect
2 dependency problems
```

That is exercise E06, and it is also, in miniature, what a real dependency scanner does on every build: read the lockfile, look each entry up, fail if any match.

## Real-life scenario

A startup ships fast. To get a feature out, an engineer copies an install command from a forum post. The package name is one letter off the real one — a typosquat — and installing it runs a script that reads the project's environment file and sends the cloud keys to a stranger. Nobody looked, because "it is just a library".

Two cheap habits would have caught it. First, a dependency check in the build that compares every installed package against a list of known-bad ones; the typosquat was already reported. Second, pinning exact versions in a lockfile and reviewing additions, so a new package name gets a second pair of eyes before it runs on a developer's machine.

*What if the cloud keys had been read-only and scoped to one bucket?* The theft would still be bad, but the blast radius would be one bucket, not the whole account. "An access role that can do only its job" is why least privilege keeps turning up.

*What if audit logging had been off?* Then nobody could ever reconstruct what the stolen keys did. The first rule of the cloud is that the log stays on, precisely so that the day you are breached, you can see how far it went.

## Common mistakes

- Treating a library as safe because it is popular. Popular is exactly what an attacker takes over.
- Floating version ranges, so you cannot even say which code you shipped.
- Turning off audit logging to reduce noise or cost. Now the attacker is invisible.
- A cloud role with "allow everything" because scoping it was fiddly.
- Checking dependencies once, at the start, and never again as new advisories are published.

## Check yourself

1. Why are cloud misconfiguration and a bad dependency "found by looking", not by waiting?
2. What is a lockfile, and why does pinning exact versions help a defender?
3. What is typosquatting, and what cheap habit catches it?
4. Why must audit logging stay on even though it costs money and makes noise?
5. How does least privilege shrink the damage when a cloud key is stolen?

## Sources

Composed from the CIS Benchmarks, the OWASP Dependency-Check project, the OWASP Top 10 entries on vulnerable components and misconfiguration, and the MITRE ATT&CK techniques for cloud infrastructure and supply-chain compromise.

**Legal practice:** build a dependency check into one of your own projects and watch it fail on an out-of-date library, then upgrade until it passes. That is the whole loop, on code you own.
