---
id: c01
title: The job, and the permission that makes it legal
minutes: 50
---

## Concept

A penetration tester is someone a company pays to break in before a criminal does, and then to explain exactly how, so the hole can be closed. The work is the same work an attacker does. The only difference is a piece of paper: a written agreement that says *this system, these dates, these methods, and nothing else*. Without that paper, the same keystrokes are a crime, in almost every country. With it, they are a profession that pays well and is hard to hire for.

So the first skill is not a tool. It is the discipline of staying inside a line you agreed in advance. A tester who is brilliant at finding holes but cannot be trusted to stay in scope is not employable, because the risk is too large. A tester who is merely good, and absolutely disciplined, is hired again and again.

This module teaches you to see systems the way an attacker sees them. Every lesson pairs that view with its opposite: the log line that gives the attacker away, and the change that shuts the door. You learn the attack well enough to **recognise, detect and repair** it. You do not practise running it here. You practise that in the legal laboratories linked under each lesson, on targets built for exactly that, where the paperwork is already done for you.

## Deep dive

A professional engagement has a shape, and it is worth knowing before any technique.

**Scope.** A list of exactly what you may touch: which addresses, which hostnames, which accounts. Everything not on the list is out, by default. A single IP address typed wrong can mean you tested a hospital that was never your client. "Closed by default", the rule you met for access control in Module 5, is the rule for scope too.

**Rules of engagement.** What you may *do* to what is in scope. May you try to knock a service over, or only look? May you test during business hours? Who do you phone if you find something that is being exploited right now, by somebody else? These are agreed before you start.

**Authorisation.** A named person with the authority to say yes has said yes, in writing, and you keep that letter for the whole job. If the system belongs to a third party (a cloud host, a payment provider), their rules apply too, and often they must also agree.

**Reporting.** The real product is not the break-in. It is a document that a non-expert can act on: what you found, how serious it is, how to fix it, and how to notice if it comes back. You met this in Module 4. Here it grows a new section: for each finding, the detection that would have caught you.

A useful habit from the first day: name every finding in a shared language. **MITRE ATT&CK** is a public catalogue of real attacker behaviour, each item with an identifier, a description, and notes on how to detect and mitigate it. When your report says "credential stuffing (ATT&CK T1110.004)", a defender anywhere in the world knows precisely what to watch for. Its defender twin, **D3FEND**, names the countermeasures.

## Technical example

A scope is data, and a scope check is a program. Here is the whole idea in a few lines: a target is allowed only if it appears on the list, and the default is no.

```python
SCOPE = {"10.0.0.5", "10.0.0.6", "app.lab.test"}

def may_i_touch(target, scope=SCOPE):
    return target in scope          # anything not named is out, by default

for t in ["10.0.0.5", "10.0.0.7", "app.lab.test", "bank.example.com"]:
    print(t, "->", "in scope" if may_i_touch(t) else "STOP, out of scope")
```

It prints:

```text
10.0.0.5 -> in scope
10.0.0.7 -> STOP, out of scope
app.lab.test -> in scope
bank.example.com -> STOP, out of scope
```

That `in` test, and the habit behind it, is the whole of exercise E01. A real scope also carries the dates and the methods, but the shape never changes: unknown means stop.

## Real-life scenario

A small firm is hired to test a shop's website. The letter names one hostname, `shop.example`. On the first morning the tester notices that the same server also answers for `mail.example`, the shop owner's personal email. It would be easy to look. It is not in scope.

The tester stops, writes one line in the notes ("mail.example seen on the same server, out of scope, not touched"), and phones the client to ask whether they want it added. The client says no, it is a separate contract.

*What if the tester had "just looked"?* Then every finding in the whole report is poisoned, because the client can no longer be sure the tester stayed inside any line. The firm would likely lose the client and, if the email belonged to a third party, could be charged with a crime. One look is not worth a career.

*What if the client had said "yes, add it", on the phone?* Then the tester still waits for it in writing. A spoken yes is not the paper.

## Common mistakes

- Treating scope as a suggestion. It is the thing that makes the work legal.
- A scope with addresses but no dates, so a test months later is unauthorised.
- No named person with authority to authorise, so nobody could actually say yes.
- A report that proves the break-in but never says how to fix it or how to detect it.
- Testing a system a client "uses" but does not own (their cloud host, their payment provider) without that third party's agreement.

## Check yourself

1. In one sentence, what is the only difference between a penetration test and a crime?
2. Why is "closed by default" the right rule for a scope?
3. A finding reads "we got in". What two things must a finished finding add?
4. What does mapping a finding to MITRE ATT&CK give a defender?
5. The client says yes on the phone to adding a system. Do you start? Why or why not?

## Sources

Composed from NIST SP 800-115 (Technical Guide to Information Security Testing and Assessment), the MITRE ATT&CK and D3FEND project pages, and the CISA Secure by Design guidance.

**Legal practice:** the laboratories linked in this module (PortSwigger Web Security Academy, TryHackMe, Hack The Box) come with permission already granted for their own targets. That is the only kind of target you touch while you learn.
