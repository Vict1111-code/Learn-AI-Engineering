---
id: c03
title: Ship it, and the launch review
minutes: 45
---

## In plain words

Before a new bus route opens, the owner, the drivers and the safety officer walk through the same list: the route, the fares, what happens when a bus breaks down, and who to call at night. Because the list is always the same, nobody has to remember to ask the important questions. A launch review is that walk-through for your service, written down so others can trust it and run it. The thing to remember: if someone else cannot run your service from your document, it is not ready to launch.

## Concept

A **launch review** (Google calls its version a production readiness review) is a short, honest document and a meeting where the people who will depend on a service, operate it and secure it check that it is ready. It asks the same questions for every launch, so nothing important depends on someone remembering to ask. Your `LAUNCH.md` is that document, and your deploy files are its evidence: the Dockerfile shows how the service is packaged, the workflow shows that nothing reaches users without passing the launch check, and `slo.json` shows what you promise and when someone will be woken.

A good review covers six things: architecture, the decisions and their numbers, cost, operations (SLOs, alerts, runbooks), the rollout and rollback plan, and risks.

## Deep dive

**The deploy files, briefly.** Module 6.4's rules apply: a pinned, slim base image; dependencies installed before the code is copied, so builds are fast; a non-root user; a health check calling `/healthz`; secrets injected by the platform at run time, never written into the image. The workflow runs the launch check and tests on every pull request, builds one image on merge, deploys that same image to staging, runs a smoke test, then deploys to production through a protected environment that needs an approval, with a canary (Module 6.4) that watches the SLOs.

**SLOs and alerts in one file.** Write them down where the team and the tools can read them. For Kora Assist: requests answered within 8 seconds, answers within 4 seconds, and sampled answers that cite only the caller's articles and pass validation. Each has a target and a 30-day window. The alerts use the burn-rate rules from Module 6.6, with a page on fast burns of availability and quality and tickets for slow burns.

**Cost at ten times the traffic.** Multiply carefully: what grows linearly (model calls that miss the cache), what grows slower (cache hit rate usually rises with traffic, because popular questions repeat), and what grows in steps (servers, a bigger database plan). Then say where self-hosting (Module 6.3) would start to pay off, if ever.

**Operating the models over time.** The router's rule ("short questions go to the small model") is a model decision and can go stale: a provider update can change what the small model does well, and new products bring new kinds of questions. The plan from Module 6.5 applies: log which model answered what, sample answers for quality, watch for drift in question length and topics, and re-run the evaluation before changing models or prompts. Prompts and the model choice are versioned with the code and go through the same gate.

**Rollout and rollback.** Start with a canary of a small share of traffic for one tenant, then both tenants, then everyone. Define in advance what makes you stop (an SLO burn alert, a quality drop, a cost per request above budget) and how to roll back (redeploy the previous image; switch the router with a flag). Note what a rollback cannot undo: answers already sent, data already written.

**Risks, honestly.** The first month's real risks are rarely the dramatic ones. Typical: a provider changes a model and quality drops silently; one tenant's traffic grows faster than planned and hits the rate limits; a new kind of question leaks through the router to the wrong model; the cache serves outdated policy after a help article changes. For each, say what detects it and what you will do.

**The meeting.** Send the document a day ahead. In the meeting, walk through risks and open questions, not the whole document. Leave with a decision (launch, launch with conditions, or not yet) and a list of conditions with owners.

## Real-life scenario

A startup launched an AI meeting-notes feature on a Friday afternoon without a review. Over the weekend, traffic from a large customer exceeded their provider's rate limit; their service retried every 429 immediately, the provider throttled them harder, and every customer's notes failed until Monday. The postmortem's first action was a one-page launch checklist: rate limits and backoff, a fallback, a paging alert tied to an SLO, and "no launches on Fridays without an on-call person who knows the service".

**What if** they had held a review but treated it as a formality? The checklist questions would have been asked and answered "we'll be fine". A review is only as good as the evidence behind its answers, which is why yours comes with a launch check, deploy files and numbers.

## Check yourself

1. What six things should a launch review cover?
2. Why should the same image be deployed to staging and production?
3. How would you estimate cost at ten times the traffic, and what grows slower than traffic?
4. Name two risks for an AI service in its first month that a normal web service would not have, and how you would detect each.
