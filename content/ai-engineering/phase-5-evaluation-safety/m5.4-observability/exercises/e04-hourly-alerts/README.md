# E04. Hourly alerts that do not cry wolf

**Scenario.** A tool your assistant calls sometimes fails. One failure in an hour is normal; a third of calls failing is an incident. You write the alert rule: compare each hour with a baseline, ignore hours with too little traffic, and only fire when the problem lasts.

Only the Python standard library is needed.

**Task.** In `solution.py`. An event is a dict `{"hour": "2027-01-08T03:00", "key": "order_lookup", "bad": bool}`. Hour strings sort in time order.

- `hourly(events)`: a dict from key to a dict from hour to `[bad, total]`.
- `baseline(counts, hours)`: for one key's hourly counts, the pooled bad rate over the given hours (total bad divided by total events in those hours), or `0.0` if there were no events.
- `alert_hours(counts, threshold, min_n)`: the sorted list of hours with at least `min_n` events whose bad rate is strictly greater than `threshold`.
- `incidents(counts, threshold, min_n, run=2)`: the start hours of incidents, sorted. An incident is a run of at least `run` alert hours that are consecutive in the list of hours that have data for this key (an hour with no events breaks nothing, an hour with events below the threshold or under `min_n` breaks the run). Report each run once, by its first hour.
- `threshold_for(base, factor, floor)`: `max(base * factor, floor)`, so a key with a near-zero baseline still needs a meaningful jump.

**What if** you alerted on every hour over the threshold? With 8 calls an hour and a 1 percent normal failure rate, one unlucky failure already reads as 12.5 percent. People mute an alert that fires for that, and then miss the real one.
