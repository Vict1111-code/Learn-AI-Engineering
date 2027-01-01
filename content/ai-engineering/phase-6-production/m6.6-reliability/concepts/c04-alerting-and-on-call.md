---
id: c04
title: Alerting on what users feel, and being on call
minutes: 45
---

## In plain words

A smoke alarm that rings every time someone makes toast soon gets its battery taken out. Then it is silent on the day of a real fire. A good alarm rings for smoke that keeps growing, and stops when the smoke clears. Alerts for a service are the same: they should wake a person only when users are really being hurt and something must be done now. The thing to remember: every alert that wakes someone must matter, or people stop listening to all of them.

## Concept

An alert should wake someone only when users are being hurt, or soon will be, and something must be done now. Every other alert teaches people to ignore alerts. The SRE Workbook's chapter on alerting on SLOs recommends alerting on the **error budget burn rate**: how fast the service is spending its budget, measured over two windows at once.

- The **long window** (an hour, six hours) makes sure the problem is big enough to matter.
- The **short window** (5 minutes, 30 minutes) makes sure it is still happening, so the alert stops soon after the problem does.

For a 30-day SLO, the workbook's recommended starting point is: **page** when the burn rate is at least 14.4 over 1 hour and 5 minutes (2% of the month's budget gone in an hour), **page** when it is at least 6 over 6 hours and 30 minutes (5% in six hours), and open a **ticket** when it is at least 1 over 3 days and 6 hours (10% in three days). Fast burns wake someone; slow burns become work for the next day.

## Deep dive

**Why not a simple threshold.** "Page if errors exceed 1% for 5 minutes" fires for a single bad minute at 3 a.m. (a 30% blip is 6% over 5 minutes) and stays silent through a day of 0.9% errors that eats almost the whole monthly budget of a 99.5% SLO. Burn-rate rules are tied to the promise you made, so they answer the right question: at this rate, will we break the SLO?

**Pages, tickets and dashboards.** A page interrupts a person now. A ticket is work for working hours. A dashboard is for looking when you want to. Most signals belong on dashboards: CPU, memory, provider latency, breaker state, fallback share, cost per hour (Module 6.2). Page on symptoms users feel (the SLOs), not on causes (one server's CPU); causes are what you look at after the page.

**Alerts for AI-specific harm.** Add burn-rate alerts on your quality SLI (answers failing validation, groundedness dropping) and on cost (spend per hour far above normal, Module 6.2's guard). A silent model change at the provider can keep availability perfect while answers get worse.

**Every page needs a runbook.** A runbook says what the alert means, how to confirm it, how to find the likely causes (the dashboards to open), what to do for each, and when to escalate. The person paged may be tired and new to this part of the system. Link the runbook from the alert itself.

**On-call that people can sustain.** A rotation of at least a handful of people, a primary and a secondary, handovers between shifts, and a limit on how many pages a shift should get (the SRE book suggests at most about two incidents per 12-hour shift). Count pages per week and treat a noisy week as a bug to fix: delete, tune or downgrade every alert that paged without needing action.

**Test alerts.** Replay past incidents and normal weeks through the rules (as the project's checker does) and check they would have paged when they should and stayed quiet otherwise. Alert rules are code: review and version them.

## Technical example

Compare a simple threshold with a burn-rate rule on three situations, for a 99.5% SLO:

```python
def simple(error_5m):
    return error_5m > 0.01

def burn_rate_page(error_1h, error_5m, slo=0.995):
    budget = 1 - slo
    return error_1h / budget >= 14.4 and error_5m / budget >= 14.4

cases = {
    "one bad minute (30% errors)": (0.3 / 60, 0.3 / 5),
    "full outage, 10 minutes in": (10 / 60, 1.0),
    "steady 0.9% errors all day": (0.009, 0.009),
}
for name, (err_1h, err_5m) in cases.items():
    print(f"{name:30} simple: {'PAGE' if simple(err_5m) else '-':4}   burn rate: {'PAGE' if burn_rate_page(err_1h, err_5m) else '-'}")
```

It prints:

```text
one bad minute (30% errors)    simple: PAGE   burn rate: -
full outage, 10 minutes in     simple: PAGE   burn rate: PAGE
steady 0.9% errors all day     simple: -      burn rate: -
```

Both page for the outage. The simple rule also pages for the harmless minute, and neither pages for the slow burn, which is the ticket rule's job.

## Real-life scenario

An AI startup's on-call engineer was paged 40 times a week, mostly by CPU and single-error alerts; she muted her phone at night, and slept through a real outage. The team deleted every alert that had not led to action in a month, replaced the rest with burn-rate alerts on three SLOs (availability, latency, answer validity), added a ticket rule for slow burns, and wrote a one-page runbook for each. Pages dropped to about two a week, each of them real.

**What if** they had only raised the thresholds of the old alerts? There would have been fewer pages, but the alerts would still have been about causes, not user harm, and a slow burn of failed answers would still have gone unnoticed until a customer complained.

## Common mistakes

- Paging on causes (CPU, one server) instead of user-facing symptoms.
- Short windows only, so blips page; long windows only, so pages never stop.
- No runbook linked from the alert.
- Never deleting alerts that page without needing action.
- No alerts on answer quality or cost for AI features.

## Check yourself

1. What does a burn rate of 14.4 mean for a 30-day budget?
2. Why does a burn-rate alert need both a long and a short window?
3. Which signals would you page on for an AI assistant, and which would you only put on a dashboard?
4. What belongs in a runbook?
