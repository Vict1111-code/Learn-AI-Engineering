---
id: c02
title: Metrics, SLOs and alerts that people trust
minutes: 55
---

## In plain words

A bus park manager does not follow every bus. She watches a few numbers on a board: how many buses left, how late the slowest ones were, how many broke down. She also writes down a promise, such as "nearly every bus leaves within 15 minutes", and rings the owner only when the promise is really at risk, not for every single late bus. Metrics, promises and alerts work the same way for an AI service. Remember this: watch the slow and failed requests, not the average, and only wake people for real trouble.

## Concept

Traces explain one request. **Metrics** watch all of them. Google's SRE book names four **golden signals** for any service, and they apply to AI apps with a few additions:

| Signal | For an AI app | Typical metric |
|---|---|---|
| Latency | Time to the full answer, and time to first token when you stream | p50, p95, p99 per route |
| Traffic | Requests, conversations, tokens | Per minute, per route |
| Errors | Failed requests, tool errors, refusals, truncated answers | Rate per route and per tool |
| Saturation | Rate limits, queue length, GPU use for self-hosted models | Share of capacity used |
| **Cost** (added) | Dollars per request and per day | Cost per trace, by route and prompt version |
| **Quality** (added) | Thumbs-down, escalations, retries, online judge scores | Rates per route, per prompt version |

A **service level objective (SLO)** turns a metric into a promise: "95 percent of conversations get an answer within 6 seconds without an error, measured over 30 days". The 5 percent you are allowed to miss is the **error budget**. Alerts should fire when the budget is being spent too fast, not every time a number wiggles.

## Deep dive

**Percentiles, not averages.** Latency is skewed: most requests are quick, and a few take very long. The mean hides the slow tail, and the slow tail is the users who give up. The SRE book warns that the 99th percentile of one backend can become the median of the frontend that calls it many times, which is exactly what happens when an agent calls a slow tool on every step. Report p50 for the typical user and p95 or p99 for the unlucky ones, per route, because routes differ.

**Time to first token.** With streaming, the user sees text start long before it finishes. Track time to first token separately from total time; a model change can make one better and the other worse.

**Cost as a first-class metric.** Model calls are billed per token, and agents can multiply them. Track cost per request, grouped by route and prompt version, and a daily total with a budget. A cost spike is often the first sign of a loop or a prompt that makes the model chatty.

**Quality signals online.** You cannot label production traffic as you labelled your golden set, but you have proxies:

- **Explicit feedback**: thumbs up or down, star ratings. Sparse (often 1 to 5 percent of users vote) and biased toward unhappy users, so watch the rate's trend rather than its level.
- **Implicit feedback**: the user rephrases the same question, asks for a human, abandons the conversation, or copies the answer.
- **Online evals**: run cheap code checks on every response (valid JSON, no phone numbers outside the allow-list, a citation present) and a validated judge (Module 5.2) on a random sample.

**Dashboards: one screen, grouped by what changes.** A useful first dashboard has the golden signals plus cost and quality, with a selector for route, prompt version and model. Grouping matters more than more charts: a daily average blends every cause together, as the project in this module shows.

**Alerts that people do not mute.** An alert is only useful if people act on it. Rules of thumb:

- Alert on symptoms users feel (SLO burn, error rate, cost) rather than on every internal number.
- Compare with a baseline (the same hour last week, or the last two days), not a fixed number picked once.
- Require a minimum amount of traffic, so 1 failure in 3 requests at 4 a.m. does not page anyone.
- Require persistence (two consecutive windows over the threshold) for slow-moving problems; page immediately only for severe ones.
- Each alert says what it means and links to a dashboard or a saved trace query.

**Error-budget burn rate.** If your SLO allows 5 percent bad requests over 30 days and you are spending budget at 10 times the sustainable rate, you will run out in 3 days. Alerting on burn rate (for example, 14 times over the last hour, or 6 times over the last 6 hours) catches fast and slow failures without false alarms from a single bad minute.

## Technical example

A day of requests for two routes: the averages look similar, the percentiles and the SLO do not:

```python
import math
import random

rng = random.Random(4)
faq = [rng.randint(900, 2500) for _ in range(500)]
refund = [rng.randint(1500, 4000) for _ in range(470)] + [rng.randint(9000, 20000) for _ in range(30)]

def pct(values, q):
    values = sorted(values)
    return values[math.ceil(q / 100 * len(values)) - 1]

for name, lat in (("faq", faq), ("refund", refund)):
    mean = sum(lat) / len(lat)
    print(f"{name:7} mean {mean:6.0f}  p50 {pct(lat, 50):6}  p95 {pct(lat, 95):6}  p99 {pct(lat, 99):6}")

good = sum(x <= 6000 for x in faq + refund) / len(faq + refund)
objective = 0.95
burn = (1 - good) / (1 - objective)
print(f"within 6 s: {good:.1%}; error budget burn rate {burn:.2f}x")
```

It prints:

```text
faq     mean   1673  p50   1647  p95   2405  p99   2484
refund  mean   3383  p50   2740  p95   9761  p99  17319
within 6 s: 97.0%; error budget burn rate 0.60x
```

The refund route's mean is about 1.7 seconds above the FAQ route's, which looks manageable, but 1 in 20 refund users waits over 9 seconds. Overall the service is spending its error budget at a little over half the sustainable rate, so no page is needed yet; the refund tail goes on the team's list.

## Real-life scenario

A recruitment platform's interview-scheduling assistant had one alert: "error rate above 1 percent for 5 minutes". It paged the on-call engineer most nights, when traffic was so low that a single failure crossed the line, and the team started ignoring it. Then a calendar API change broke 30 percent of bookings for one employer on a Saturday, and nobody looked until Monday. They replaced the alert with an SLO-based one: page when the 1-hour burn rate is above 14 times and at least 50 requests were made, and open a ticket when the 6-hour burn rate is above 6 times. Night pages stopped, and a similar break the next month paged within 40 minutes.

**What if** they had grouped errors by employer and calendar provider? The Saturday break would have stood out on the dashboard even before the alert fired.

## Common mistakes

- Watching average latency instead of p95 and p99.
- One global dashboard with no grouping by route, prompt version or model.
- Alerts with fixed thresholds and no minimum traffic, which fire at night and get muted.
- No cost metric until the monthly bill arrives.
- Treating thumbs-down rate as a quality score instead of a trend to watch.

## Check yourself

1. Why can a fast median hide a bad user experience?
2. Your SLO is 99 percent of requests good over 30 days. What is the error budget, and what does a burn rate of 10 mean?
3. Name two implicit quality signals you could log for a support assistant.
4. Why should an alert require a minimum number of requests?
