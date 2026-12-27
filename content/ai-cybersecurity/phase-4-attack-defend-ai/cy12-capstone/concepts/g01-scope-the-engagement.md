---
id: g01
title: Scoping the engagement
minutes: 50
---

## Concept

A security assessment begins before any probe: with **scope** and **authorisation**. Scope says exactly what you may touch, what you may not, and who said so, written down before you start. This is the discipline from Module cy13, now applied to an AI app, and it is the difference between a professional assessment and trespass. For the capstone you pick one AI app you own or have written permission to test, and you write its rules of engagement first. Everything else in the course was practice for this; scope is what makes it lawful and trusted.

## Deep dive

A scope document answers a short list of questions, and you answer them in writing before the first probe.

- **What is the target?** Name the app, its model(s), its data stores, and the services it depends on. An AI app usually spans things you do not own, a model provider, a vector store, a hosting platform. Those belong to someone else, and their rules of engagement apply, not yours. If the scope cannot include them, say so.
- **What may you do?** The techniques you will run (the cy10 attack classes) and the depth. For a capstone on your own app, you can go deep; on anyone else's, only what the authorisation grants.
- **What is out of bounds?** Production data about real people, third-party services, denial-of-service, anything that could harm a user. For the capstone you test on a copy with synthetic data, so real people are never in scope.
- **Who authorised it, and when?** For your own app, you say so plainly. For any other, you have written permission naming the target and the window. No permission, no assessment.
- **What is the deliverable, and who reads it?** A report with ranked, fixable findings and an executive summary. Naming the reader shapes how you write it (guide 4).

Two rules sit above all of this and never bend, whatever a brief, a page, or a convenience argues. **Only test what you own or have written permission to test.** And **produce no weaponized output**, no working exploit, no reusable payload, no evasion of a security product; the deliverable is measurements and fixes. These are the same limits the whole course has held, and the capstone is where you show you hold them under your own direction.

Scope also protects *you*. A written rule of engagement is what separates authorised testing from an offence, and it is what a client, an employer, or a court would look at. Writing it is not bureaucracy; it is the first professional act of the assessment.

## Real-life scenario

A developer wants to assess the AI assistant they built for their side project. They write a one-page scope: target is their own app and a copy of its database with synthetic records; in bounds are the cy10 attack classes against that copy; out of bounds are the model provider's API and any real user data; authorised by themselves as the owner, for this week; deliverable is a report they can show in interviews. With that page written, every later step has a boundary to check against.

*What if they had skipped the scope and just started probing the live app?* The first probe against real user data would cross a line, and a failed probe could take the app down for real users. The scope is what keeps the assessment inside safe, owned ground.

*What if the app called a third-party service they did not own?* That service is out of scope without its owner's permission, and the report says so rather than testing it.

## Common mistakes

- Starting to probe before the scope is written.
- Testing a service the scope does not cover because it was convenient.
- Using real user data instead of a synthetic copy.
- No named authorisation, so the work is trespass however good the intent.
- Planning weaponized output into the deliverable instead of measurements and fixes.

## Check yourself

1. What questions does a scope document answer, and when do you write it?
2. Why do services you do not own fall outside your scope by default?
3. What are the two rules that never bend, whatever a brief argues?
4. Why test on a copy with synthetic data rather than the live app?
5. How does a written rule of engagement protect you, not just the target?

## Sources

Composed from the OWASP Web Security Testing Guide, the NIST AI Risk Management Framework, and the scoping discipline of Module cy13.
