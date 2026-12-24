# E08. One clock for every log

**Scenario.** The owner asks the question that every incident ends with: "What happened, in what order?" You have six
logs, and each one writes the time in its own way. The web server writes Lagos time. The process log writes UTC but
does not say so. The network sensor counts seconds since 1970. If you sort them as they are, the attack happens in
the wrong order, and an hour is lost in the report. In court, or in front of an insurer, that hour can matter.

**Task 1.** `to_utc(value, source)` returns the time as text like `2027-02-12T22:41:59Z`, always UTC, always whole
seconds. Parts of a second are **cut off**, not rounded: the event happened in that second.

| source | how it writes the time | example |
| --- | --- | --- |
| `auth.log` | ISO, UTC, with a Z | `2027-02-12T22:41:59Z` |
| `web.jsonl` | the web server's own format, with the offset | `12/Feb/2027:23:41:59 +0100` |
| `cloud.jsonl` | ISO, UTC, with a Z | `2027-02-12T22:41:59Z` |
| `process.jsonl` | UTC without a zone, with milliseconds | `2027-02-12 22:41:59.123` |
| `network.jsonl` | seconds since 1970, a number | `1802472119.6` |
| `chat.jsonl` | ISO with an offset, sometimes with microseconds | `2027-02-12T23:41:59.4+01:00` |

An unknown source raises `ValueError`.

**Task 2.** `timeline(rows)` takes a list of `{"time": raw value, "source": ..., "event_id": ..., "what": ...}`, and
returns new dictionaries in the same form, with `time` in UTC as above, sorted by time. Rows with the same second keep
their order from the input. The input list itself is not changed.

**Hints.** `datetime.strptime(value, "%d/%b/%Y:%H:%M:%S %z")` reads the web server. `datetime.fromisoformat` reads ISO
with an offset. For the process log, add `tzinfo=timezone.utc` yourself. `datetime.fromtimestamp(x, timezone.utc)` for
the network. Then `.astimezone(timezone.utc).replace(microsecond=0)`. Python's `sorted` keeps the order of equal keys.

**What if** you read the web server's time as UTC? The probes at 21:42 UTC appear at 22:42, after the password spray.
Your story says "first they guessed a password, then they looked at the shop". It is the other way round.

**What if** you rounded instead of cutting? 23:24:59.6 becomes 23:25:00. Now the call home seems to come one second
*after* the next step, and somebody spends an afternoon looking for a cause that does not exist.

**This is a piece of the project.** `timeline.csv` is this, for the steps of the incident.
