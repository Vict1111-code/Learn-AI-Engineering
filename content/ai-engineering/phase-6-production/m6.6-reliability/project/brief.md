# Project: Keep Kora Assist Answering

## The real problem

Kora Assist calls a hosted model for every answer. Last month the provider had a 10-minute outage and Kora Assist went down with it: every request waited 30 seconds and failed, the retries made the provider's recovery slower, and the on-call engineer found out from a customer on social media, 40 minutes in. A week later a single bad minute paged her at 3 a.m. for nothing.

You make the service keep answering when its dependencies fail, and make the alerts wake someone only when users are really being hurt.

## What you get

From the project files:

- `sim.py`: six hours of traffic (two requests a second, each with an 8-second deadline) against three ways to answer: the **primary** model (best answers), a **fallback** model from another provider (slightly worse, quality 0.9) and a **cache** of stored answers for common questions (about 20% of requests, quality 0.85). Three incidents hit the primary during the run: a full outage, a slowdown and a one-minute blip. The primary also answers 429 to more than 5 calls in one second. Read the module docstring: it is the whole contract.
- `resilience.py` and `alerts.py`: starting versions that do the naive thing.
- `reliability_check.py`: runs your policy through the simulation, runs your alerts on several synthetic weeks, and prints PASS or FAIL for each check.

## What you build

### 1. `resilience.py`: a `Policy` with `handle(req, now, call)`

For each request, decide which providers to call, with which timeouts, in which order. Keep state between requests (for example a circuit breaker). The checker requires:

- availability (answered within 8 s) of at least 99.5% over the run, and at least 98% during each incident;
- p95 latency of at most 3 s overall and 6 s during the slowdown;
- at most 300 calls to the primary during each 10-minute incident (leave a sick dependency alone);
- at most 1.3 calls per request, and under 1% of primary calls rate limited (no retry storms);
- back on the primary within a minute after each incident;
- average answer quality of at least 0.98 (the fallback is for emergencies, not every day).

### 2. `alerts.py`: `evaluate(series)`

The service's SLO is 99.5% of requests answered over 30 days. Given one `{"good", "total"}` per minute, return the alerts your rules raise. The checker feeds it synthetic weeks and requires: no alert in a normal week or for a one-minute blip; a page within 5 minutes of a full outage that stops within 35 minutes after it ends; a page during a 5-hour 4% error rate; and a ticket, but no page, for a 2% error rate lasting a day. Lesson 4 shows the rules that do this.

## The write-up: `RELIABILITY.md` (one to two pages)

- **SLOs**: the SLIs and SLOs you would set for Kora Assist (availability, latency, answer quality) and the error budget each gives per month.
- **Your policy**: the timeouts, breaker settings and fallback order you chose, with the numbers from the simulation that justify them.
- **Your alerts**: each rule, what it catches and what it ignores, and who gets paged.
- **A runbook** for "primary provider down": how the on-call person confirms it, what the service does by itself, what they do, and how they know it is over.
- **A blameless postmortem** of last month's outage (the story above), with timeline, impact, causes, what went well, and actions with owners.

## Out of scope

Real providers, real concurrency and a real alerting system. The simulation and the minute series stand in for them.

## Hints

- Start with a timeout on every call. Then add the fallback. Then the breaker. Run the checker after each step and watch which checks turn green.
- A breaker that never lets a probe through keeps you on the fallback forever; one that probes on every request is not a breaker.
- Retrying the primary when it is down or rate limiting you makes things worse. Spend the deadline on a different provider instead.
- Exercises 2 and 3 build the breaker and the burn-rate rules.
