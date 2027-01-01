# E07. A postmortem timeline from the logs

**Scenario.** The postmortem meeting for last Tuesday's outage is tomorrow, and the first thing it needs is a **timeline** that everyone agrees on: when users started to be hurt, when anyone noticed, when the harm stopped. Memory is bad at this; logs are good at it. Four systems wrote about the incident: the gateway, the model client, the alerting system and the on-call chat bot. Each has its own log, in time order, with times in UTC. You merge them and pull out the numbers every postmortem reports: time to detect, time to mitigate, and how long users were affected.

Only the Python standard library is needed (`datetime`).

**Task.** In `solution.py`. A line looks like `2027-01-05T14:20:05Z ERROR provider timeout after 30 s`: the UTC time, a level (`INFO`, `WARN` or `ERROR`) and a message.

- `parse(source, line)`: return a dict with `time` (a `datetime`), `source`, `level` and `message`. Raise `ValueError` if the line does not have that form.
- `timeline(logs)`: `logs` maps a source name to its list of lines. Parse every non-blank line and return all events in time order; events at the same second keep the order of the source names, sorted alphabetically, and then their order in the file.
- `key_times(events)`: a dict with four times (or `None` when missing):
  - `start`: the first `ERROR`;
  - `detected`: the first event from the source `alerts` at or after `start`;
  - `mitigated`: the first event from the source `oncall` whose message starts with `mitigated`, at or after `start`;
  - `end`: the last `ERROR`.
- `durations(key)`: minutes from `start` to `detected`, to `mitigated` and to `end`, as `{"to_detect", "to_mitigate", "user_impact"}`, each rounded to 1 place (`None` if a time is missing).
- `render(events)`: one string per event, `"HH:MM:SS source LEVEL message"`, with the source padded to 8 characters, ready to paste into the postmortem.

**Why this is a piece of the project.** `RELIABILITY.md` asks for a blameless postmortem with a timeline and the impact. Building the timeline from the logs keeps it about what the systems did, not about who remembers what.

**What if** one server's clock is two minutes fast? Its events land in the wrong place, and the timeline may show the fix before the problem. Keep clocks synchronised (NTP) and log in UTC; when a clock was off, say so in the postmortem and correct it by hand, in writing.

**What if** `to_detect` is much longer than `to_mitigate`? Then the alerts, not the people, were the slow part. That points at the action items: a faster burn-rate rule, or a probe from outside, not "work faster".
