---
id: c04
title: From a signal to a fix, and back into evals
minutes: 50
---

## In plain words

When a generator in an estate keeps cutting out, a good electrician does not guess. She asks when it started, which houses are affected, and what changed that day, then tests one cause at a time. After the fix she watches that it stays fixed, and adds a check so she will hear about it sooner next time. Incidents in an AI system are handled the same way: notice, narrow down, read a few examples, fix, confirm, and turn what you learned into new tests. Remember this: narrow the problem by time and by kind before you read the details.

## Concept

Observability earns its keep during incidents: something moved, and you need to know what, since when, why, and how to stop it happening again. A repeatable path helps more than clever tools:

1. **Notice**: an alert fires or a chart looks wrong. Note the signal (cost, errors, latency, quality) and roughly when.
2. **Localise**: split the signal by every attribute you have (route, prompt version, model, tool, index, tenant) and by hour. Find the value whose traces carry the problem, and the first hour it appeared.
3. **Explain**: open three to five affected traces and read them span by span. Compare with a healthy trace from before the change.
4. **Fix and confirm**: roll back or patch, then watch the same grouped chart return to its baseline.
5. **Close the loop**: add the failing cases to your eval set, and an alert or online check that would have caught it sooner.

Step 2 is where most time is lost, and where good attributes on every trace pay off.

## Deep dive

**Why daily averages mislead.** A daily number blends every route, version and tool together. If refund traces got three times more expensive at 14:00 on Wednesday, Wednesday's average cost rises a little and Thursday's a bit more; nothing about that says "refund prompt v7". Worse, two problems can overlap: one raises latency, another raises errors, and the daily view shows only that "things got worse midweek". Group first, then look at time.

**Finding the start.** For each candidate attribute value, compute the signal per hour and compare with a **baseline**, such as the same signal over the first days of the week or the same hours last week. Mark hours over a threshold (for example, twice the baseline cost, or an error rate above 20 percent when the baseline is 1), ignore hours with too little traffic, and require two consecutive hours. The first hour of the first such run is your estimated start. Then check deploy logs and config changes around that time: incidents in AI apps very often start at a release, a prompt change, a model version change or a data refresh.

**Reading the traces.** Numbers tell you where; traces tell you why. Compare an affected trace with a healthy one:

- more model spans than usual: a loop, often from a prompt change or a tool that keeps failing;
- one long tool span with an error status: a dependency timing out;
- a retrieval span with zero results followed by a confident answer: an index or embedding problem, and the model making things up;
- a `length` finish reason: the answer was cut off by the output limit.

**Fix, then confirm on the same view.** Roll back first when users are affected and the cause is a change you made; investigate the root cause after. Then watch the grouped, hourly chart that showed the problem until it is back at its baseline for a few hours. "We deployed a fix" is not the same as "the signal recovered".

**Close the loop.** Every incident is free test data:

- copy a few affected cases (redacted) into the golden set, labelled with the right behaviour, so the same failure fails an offline eval next time (Module 5.1);
- add a check: a cost-per-trace alert grouped by prompt version, an online code check for empty retrievals, a judge run on a sample of traces for the failure mode you found;
- write a short **blameless postmortem**: what happened, impact, timeline, cause, what went well, what will change. Blameless means it is about the system and the process, not about who pressed deploy.

**Evals and observability are one loop.** Offline evals stop known failures before release; observability finds the unknown ones after release; each incident becomes a new offline eval. Teams that keep this loop turning see the same incident once.

## Technical example

Daily cost per trace rises gently. Grouped by prompt version and hour, the cause and start are obvious:

```python
from collections import defaultdict

traces = []
for hour in range(48):
    for i in range(10):
        route = "refund" if i < 4 else "faq"
        version = "v7" if route == "refund" and hour >= 30 else "v6"
        cost = 0.0032 * (3 if version == "v7" else 1) + 0.0001 * (i % 3)
        traces.append({"hour": hour, "route": route, "version": version, "cost": cost})

for day in (0, 1):
    day_costs = [t["cost"] for t in traces if t["hour"] // 24 == day]
    print(f"day {day}: cost per trace ${sum(day_costs) / len(day_costs):.4f}")

hourly = defaultdict(list)
for t in traces:
    hourly[(t["version"], t["hour"])].append(t["cost"])
baseline = sum(t["cost"] for t in traces if t["hour"] < 24) / sum(t["hour"] < 24 for t in traces)
over = sorted(h for (v, h), c in hourly.items() if sum(c) / len(c) > 2 * baseline)
starts = [h for h in over if h - 1 not in over and h + 1 in over]
version = {v for (v, h), c in hourly.items() if h in over and sum(c) / len(c) > 2 * baseline}
print(f"baseline ${baseline:.4f}; over 2x from hour {starts[0]}, version {version}")
```

It prints:

```text
day 0: cost per trace $0.0033
day 1: cost per trace $0.0052
baseline $0.0033; over 2x from hour 30, version {'v7'}
```

Day 1's average rose by nearly 60 percent, which could pass for a slow drift. Split by version and hour, it is a step change at hour 30, all in v7.

## Real-life scenario

On a Monday morning, a food-delivery company's support assistant had a 15 percent thumbs-down rate, against a usual 4 percent. The daily dashboard showed nothing else unusual. Grouping thumbs-down by retrieval index showed every down vote came from traces using the menu index rebuilt overnight; grouping by hour put the start at 02:00, when the rebuild job ran. Three traces told the story: the rebuild had used a new embedding model, but queries were still embedded with the old one, so searches returned unrelated menus. The team pointed the assistant back at the old index within 20 minutes, then added an online check ("retrieval similarity of the top result below 0.3") and a golden-set case that embeds queries and documents with the configured model and fails when they differ.

**What if** traces had not recorded the index name? The team would have seen unhappy users and correct-looking code, and spent the morning guessing.

## Common mistakes

- Starting from daily averages and debating causes instead of grouping by attribute and hour.
- Reading numbers but never opening a trace.
- Calling an incident fixed when the fix is deployed, not when the signal recovers.
- Letting incident cases evaporate instead of turning them into eval cases and checks.
- Postmortems that name a person instead of a missing safeguard.

## Check yourself

1. Why can two overlapping incidents look like one in a daily chart?
2. Describe how you would estimate the start hour of a cost incident from traces.
3. Name three span patterns that point to three different causes.
4. After an incident, what two things do you add so it is caught earlier next time?
