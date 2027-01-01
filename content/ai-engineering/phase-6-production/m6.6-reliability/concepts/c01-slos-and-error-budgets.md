---
id: c01
title: SLOs and error budgets
minutes: 45
---

## In plain words

A bus park promises that 99 buses out of 100 leave on time. That means one bus in a hundred may be late, and that small allowance is the budget. If this month has been smooth, the managers can try a new route or repaint the buses. If many buses have already been late, they stop experimenting and fix the engines. The thing to remember: a clear promise, with a small allowance for failure, tells the team when to move fast and when to slow down.

## Concept

"Make it reliable" is not a goal anyone can meet, because nothing is 100% reliable and trying to be costs more every step. Site reliability engineering (SRE), the practice Google described in its SRE books, replaces it with three precise ideas:

- A **service level indicator (SLI)** is a measured number about the service as users feel it: the share of requests answered successfully, the share answered within 3 seconds, the share of answers that pass a quality check.
- A **service level objective (SLO)** is a target for an SLI over a period: "99.5% of requests answered successfully over any 30 days".
- A **service level agreement (SLA)** is a contract with customers that attaches consequences (refunds, credits) to missing a level. It is usually looser than the SLO, so the team notices problems before customers are owed money.

The **error budget** is what the SLO allows to go wrong: with a 99.5% SLO, 0.5% of requests may fail, about 3.6 hours of full outage in 30 days. The budget turns reliability into a shared, measurable decision. When there is budget left, the team ships features, runs experiments and does risky migrations. When it is spent, the team slows down and works on reliability until it recovers.

## Deep dive

**Choose SLIs users would recognise.** Measure as close to the user as you can: at the load balancer or in the client, not deep inside one service. "The model provider returned 200" is not the user's experience if the answer then failed validation. A good SLI is a ratio of good events to valid events, so it is easy to compute and compare.

**SLIs for an AI service.** Beyond availability and latency, AI features need SLIs for the answer itself:

- availability: requests that get an answer (any provider, including a fallback) within the deadline;
- latency: share under a threshold, often for time to first token as well as the full answer;
- quality: share of answers that pass automated checks (format valid, grounded in sources, not refused wrongly), measured on all traffic or a sample, with the evaluators from Module 5.2;
- freshness, for retrieval: share of answers that used an index updated within the agreed time.

**Choosing the target.** Start from what users need and what the dependencies allow. If the model provider offers 99.9%, your service cannot promise more without a fallback. Each extra nine is much harder and more expensive to reach than the last. Look at the last few months of data: an SLO you would have missed every month is not a target, it is a wish.

**Percentiles, not averages.** "Average latency 1.2 s" hides the user who waited 9 seconds. Latency SLOs are written as "95% of requests within 3 s" or "99% within 8 s". The tail is where users give up.

**Error budget policy.** The budget only works if the team agreed in advance what happens when it runs out: for example, freeze non-urgent releases, put the next sprint on reliability work, and require a postmortem for any incident that used more than 20% of the budget. Write it down and get product and engineering leads to sign it, before the first argument.

**Burn rate.** How fast the budget is being spent. A burn rate of 1 uses exactly the whole budget over the SLO period; 10 uses it ten times faster, so a 30-day budget lasts 3 days. Lesson 4 builds alerts on it.

## Technical example

How much failure different SLOs allow over 30 days, and how long the budget lasts at a few burn rates:

```python
for slo in (0.99, 0.995, 0.999, 0.9999):
    minutes = (1 - slo) * 30 * 24 * 60
    print(f"SLO {slo:.2%}: {minutes:7.1f} minutes of full outage a month")

budget_hours = 30 * 24
for rate in (1, 2, 6, 14.4):
    print(f"burn rate {rate:>4}: a 30-day budget lasts {budget_hours / rate:6.1f} hours")
```

It prints:

```text
SLO 99.00%:   432.0 minutes of full outage a month
SLO 99.50%:   216.0 minutes of full outage a month
SLO 99.90%:    43.2 minutes of full outage a month
SLO 99.99%:     4.3 minutes of full outage a month
burn rate    1: a 30-day budget lasts  720.0 hours
burn rate    2: a 30-day budget lasts  360.0 hours
burn rate    6: a 30-day budget lasts  120.0 hours
burn rate 14.4: a 30-day budget lasts   50.0 hours
```

From 99.9% to 99.99% the allowance drops from 43 minutes to about 4 a month: less than the time it takes most teams to notice an outage, let alone fix it.

## Real-life scenario

A team running an internal coding assistant promised "always available". Every provider hiccup became an urgent incident, releases were frozen after each one, and in six months they shipped almost nothing. They set an SLO of 99.5% of requests answered within 10 seconds over 30 days, measured at their gateway, with an error budget policy agreed with their manager. In the next quarter they shipped weekly, spent about 60% of the budget, and had one month where the budget ran out after a provider outage and they paused releases for a week to add a fallback model.

**What if** they had chosen 99.99%? The provider's own SLA was 99.9%, so a single provider incident would have blown the budget every month. The SLO must sit below what the dependencies make possible, or the plan must include ways around them.

## Common mistakes

- Promising 100%, or a number higher than your dependencies allow.
- Measuring SLIs inside one component instead of where users feel the service.
- Averages instead of percentiles for latency.
- An error budget with no agreed policy for when it runs out.
- SLOs for availability only, with nothing about answer quality.

## Check yourself

1. Explain the difference between an SLI, an SLO and an SLA with one example of each.
2. How many minutes of full outage does a 99.5% SLO allow in 30 days?
3. Name two SLIs specific to an AI feature.
4. What should happen when the error budget runs out, and who should agree to it?
