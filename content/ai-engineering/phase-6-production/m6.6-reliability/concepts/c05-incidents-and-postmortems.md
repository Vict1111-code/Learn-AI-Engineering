---
id: c05
title: Incidents, runbooks and postmortems
minutes: 40
---

## In plain words

When a market stall catches fire, the first job is to put out the fire, not to find out who left the stove on. Afterwards, the traders sit down and ask calmly what happened, why the fire spread, and what would stop it next time, like a fire bucket at every corner. If they only shout at one trader, the others will hide their own mistakes, and the market learns nothing. The thing to remember: stop the harm first, then learn from it without blame.

## Concept

Incidents will happen; what separates reliable teams is how quickly they **detect** them, how calmly they **respond**, and how much they **learn** afterwards.

An **incident** is any event that hurts users or threatens the SLO enough to need a coordinated response. During one, the priorities are, in order: stop the harm (**mitigate**), then understand it, then fix it properly. Rolling back a release, switching to the fallback provider, turning off a feature flag or shedding load usually comes before finding the root cause.

Afterwards comes the **postmortem**: a written account of what happened, its impact, why it happened, what went well and badly, and what will change. Google's SRE book makes it **blameless**: it looks for the causes in systems and processes and assumes everyone acted in good faith with the information they had. People who are not afraid of blame tell the truth about what they saw and did, and that truth is what makes the fixes good.

## Deep dive

**Roles.** For anything bigger than a small blip, name them: an **incident commander** who coordinates and decides (and does not debug), people who work on the fix, someone who **communicates** with users and stakeholders on a regular schedule, and someone who keeps a **timeline** of what was seen and done. One person may hold several roles in a small team, but the commander role should be explicit.

**Declare early.** Declaring an incident is cheap; declaring one late is expensive. Agree on severity levels (for example, SEV1 for many users unable to use the product, SEV3 for a minor degradation) and on who is told at each level.

**Mitigation first.** Keep a short list of safe, prepared actions for your service: roll back the last release (Module 6.4), force the circuit breaker open and use the fallback, disable an AI feature with a flag, raise shedding, scale up. They should be one command or one switch, practised in game days.

**Communicate.** Post updates at a fixed interval (every 30 minutes for a major incident), even when there is nothing new: what users experience, what is being done, when the next update is. A status page is worth having before you need it.

**The postmortem document.** A good one has: a summary; impact (users affected, duration, SLO budget used); a timeline with times; contributing causes (usually several: a change, a missing safeguard, a detection gap); what went well; what went poorly; where we got lucky; and **action items**, each specific, with an owner and a due date. Write it within a few days, review it in a meeting where the question is "how did the system allow this?", and track the actions to completion.

**Asking why, carefully.** "Five whys" helps, but incidents rarely have a single root cause. Ask what made the failure possible, what made it bigger, and what made it slow to detect and fix. "The engineer ran the wrong command" ends the inquiry; "the command had no confirmation and the runbook did not mention the risk" leads to fixes.

**AI-specific incidents.** Some incidents have no errors at all: the provider updates a model and answers change, a prompt change makes the assistant refuse valid requests, retrieval starts returning stale documents, a prompt injection makes the assistant say something harmful. Treat them like outages: detect them with quality SLIs and evaluations (Modules 5.1 to 5.4), mitigate (pin the model version, roll back the prompt), and write the postmortem.

**Learning across incidents.** Review postmortems together every few months. Repeated causes (the same missing timeout, the same untested fallback) show where to invest.

## Technical example

Compute the impact numbers for a postmortem from a timeline:

```python
timeline = [
    ("02:10", "provider starts failing; every request errors"),
    ("02:50", "a customer reports it on social media"),
    ("02:58", "on-call engineer acknowledges"),
    ("03:05", "traffic switched to the fallback model"),
    ("03:40", "provider recovers; traffic back on the primary"),
]

def minutes(hhmm):
    h, m = map(int, hhmm.split(":"))
    return h * 60 + m

start, detected, mitigated = minutes("02:10"), minutes("02:58"), minutes("03:05")
print("time to detect:  ", detected - start, "minutes")
print("time to mitigate:", mitigated - start, "minutes")
budget_minutes = 0.005 * 30 * 24 * 60
print(f"monthly budget used: {(mitigated - start) / budget_minutes:.0%}")
```

It prints:

```text
time to detect:   48 minutes
time to mitigate: 55 minutes
monthly budget used: 25%
```

The fix took 7 minutes; the detection took 48. The most valuable action items here are about alerting, not about the provider.

## Real-life scenario

A legal research startup's assistant began citing cases that did not exist after the team switched to a new model version. Nothing errored and latency improved. A customer noticed after two days. The postmortem found three contributing causes: the model change went out without running the citation evaluation set, the quality SLI only checked that citations were well formatted, not that they existed, and there was no canary for model changes. Actions: model changes go through the same eval gate and canary as code (Module 6.4), a grounding check runs on a sample of live answers with a burn-rate alert, and the model version is pinned in configuration.

**What if** the postmortem had concluded "the engineer should have tested more carefully"? The same gap would have caught the next person. Blameless postmortems find the missing safeguard, which protects everyone.

## Common mistakes

- Debugging the root cause while users are still affected, instead of mitigating first.
- No named incident commander, so everyone works and nobody coordinates.
- Silence towards users and stakeholders during the incident.
- Postmortems that blame a person, or that have actions with no owner.
- Ignoring "silent" incidents where quality drops with no errors.

## Check yourself

1. What does an incident commander do, and what do they not do?
2. List three mitigation actions you would prepare for an AI service.
3. What sections belong in a postmortem?
4. Rewrite "the engineer forgot to run the tests" as a blameless contributing cause.
