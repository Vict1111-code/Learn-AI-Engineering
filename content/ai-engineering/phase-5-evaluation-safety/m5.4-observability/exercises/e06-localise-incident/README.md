# E06. Where did the incident come from?

**Scenario.** At 11:00 the thumbs-down rate of Kora Home's assistant jumps from about 5 percent to about 20. Before reading any trace, you localise the problem (lesson 4, step 2): split the bad events by every attribute you recorded (route, prompt version, model), compare each value's bad rate in the incident window with the hours before it, and rank the values by how much worse they got. Then you find the first hour the top suspect went bad, which is usually the hour something was deployed.

Only the Python standard library is needed.

**Task.** In `solution.py`. An event is `{"hour": "11", "attrs": {attribute: value}, "bad": bool}`. Hour strings sort in time order.

- `bad_rate(events)`: the share of bad events, rounded to 4 places; `0.0` for no events.
- `split_by(events, attr)`: a dict from each value of `event["attrs"].get(attr)` to a tuple `(bad, total)`.
- `suspects(baseline, incident, attrs, min_count=20)`: for every attribute in `attrs` and every value that occurs in the incident events at least `min_count` times, a row `(attr, value, baseline_rate, incident_rate, lift)` where `lift = incident_rate - baseline_rate` and the baseline rate is `0.0` if the value never occurs in the baseline. Compute the lift from unrounded rates, then round all three to 4 places. Sort by lift, largest first, ties by attribute and value as text.
- `first_bad_hour(events, attr, value, threshold, min_count=1)`: among the events with that attribute value, the first hour (in sorted order) that has at least `min_count` such events and a bad rate of at least `threshold`; `None` if there is none.

**Why this is a piece of the project.** The project hides three incidents in a week of traces. This is the function you run first on each: it tells you which prompt version, model or route to open traces for, and since when.

**What if** you drop `min_count`? A value seen three times with three bad events tops the list with a lift of 1.0, and you spend the morning on noise. The minimum makes the ranking about values with enough traffic to mean something. Look at the small ones afterwards.

**What if** two suspects move together, such as `prompt_version=v7` and `route=refund`? Prompt v7 was only deployed on refunds, so both show up. Split one by the other: if refunds on v6 are fine, the prompt is the cause and the route is just where it lives.
