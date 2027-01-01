# E06. Downtime from a probe log

**Scenario.** A small prober checks Kora Assist's `/healthz` from outside every few seconds and appends one line per check to `probe.log`, never changing the earlier lines: `2027-01-05 14:20:05 - DOWN`. After a rough Tuesday, Amina, the support lead, asks two questions: "How long were we down, and how many times?" and "Can I trust this number?". The second question matters, because on Tuesday the prober itself was restarted, and a silence in the log is not the same as the service being up. You write the script that answers both.

Only the Python standard library is needed (`datetime`).

**Task.** In `solution.py`. Each line is `YYYY-MM-DD hh:mm:ss - STATUS`, where the status is `UP` or `DOWN`.

- `parse_line(line)`: return `(datetime, status)`. Raise `ValueError` if the line does not have this form or the status is something else.
- `read(lines)`: parse the lines that are not blank, in order, skipping (not crashing on) malformed ones. Return `(probes, bad)`: the list of `(datetime, status)` pairs and the number of skipped lines.
- `outages(probes)`: the outages as a list of `(start, end)` pairs of datetimes. An outage starts at a `DOWN` probe that follows an `UP` probe (or is the first probe) and ends at the next `UP` probe. If the log ends while the service is down, `end` is `None`.
- `downtime_seconds(probes)`: the total length of the outages that have ended, in whole seconds.
- `gaps(probes, interval=5, tolerance=3)`: the places where the prober was silent: a list of `(before, after)` pairs of consecutive probes more than `interval * tolerance` seconds apart.
- `availability(probes)`: the share of time between the first and the last probe that was not inside an outage, rounded to 4 places; `1.0` if the probes span no time. (An outage still open at the end counts until the last probe.)

**Why this is a piece of the project.** The project asks for SLOs and a postmortem with a timeline and the impact. The impact is a number like the one this script gives, and the gaps are what you write under "what we cannot know".

**What if** you counted a gap as "up"? If the prober died during the outage, the log would show the service coming back the moment the prober did, and the report would say "down for 2 minutes" about an hour-long outage. Measure the silence, and say how big it is.

**What if** the prober runs on the same server as the service? When the server goes down, the prober goes down with it, and the log shows only a gap, never `DOWN`. Probe from outside, as real users do.

*Adapted from the 01 Edu subject [piscine-devops, job-regist](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/00-Piscines/piscine-devops/quest-04-jobs-and-processes/job-regist), rewritten for this course.*
