# E08. Who got in?

**Scenario.** 58 failed logins are interesting. One *successful* login after 47 failures is an emergency. Your program must find it, and must not raise the alarm about a nurse who mistyped her password once.

**Task.** You receive a list of events, in the order in which they happened. Each one is what `read_line` gave you in E06:

```text
{"result": "failed", "user": "root", "address": "203.0.113.9"}
```

Write `summarise(events, limit=5)`. It returns a dictionary with one entry for each address:

```text
{"203.0.113.9": {"failed": 47, "got_in": True}}
```

- `failed` is the total number of failures from that address.
- `got_in` is `True` only if a success came **after** at least `limit` failures from the same address.
- Every address that appears is in the result, including those that never failed.

**Think about the order.** An address that logs in normally at 8:00 and then fails six times at 9:00 did *not* break in. The success came first. If you only count failures and successes at the end, you cannot see the difference.

**Hints.** When you meet a new address, give it a starting entry: `{"failed": 0, "got_in": False}`. For each event, first find the entry, then change it. When a success arrives, look at how many failures there are *at that moment*.

**What if** the attacker succeeds, and then fails again later? `got_in` stays `True`. He was inside. Never let a later event clean an earlier one.

**This is a piece of the project.** With E04, E06 and this one you have almost everything. The project joins them, reads a real file, and prints the report.
