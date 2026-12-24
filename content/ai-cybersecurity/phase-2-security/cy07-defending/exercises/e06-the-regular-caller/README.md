# E06. The regular caller

**Scenario.** A program that an attacker controls must ask, again and again, "is there anything for me to do?" This
is called a **beacon**, and the address it calls is the attacker's *command and control*. Each call is small, uses
HTTPS, and goes to a name that looks harmless. No single line in the network log is strange. What gives it away is the
**rhythm**: people browse in bursts, but a program calls every 45 seconds, all night.

**Task.** Write `find_beacons(records, min_calls=10, max_jitter=0.1, ours="10.0.0.0/8")`. `records` are lines of
`network.jsonl`. Only records with `"proto": "tls"` count. Group them by `(src, tls.sni)`. A group is a beacon when:

- it has at least `min_calls` records;
- its destination address `dst` is **outside** the network `ours`. Kola's own backup is as regular as a clock, and it
  is not an attack;
- the gaps between calls are regular: the standard deviation of the gaps, divided by their mean, is at most
  `max_jitter`. This number is often called the *coefficient of variation*.

Return a list sorted by `(src, sni)`, each entry `{"src": ..., "sni": ..., "every_seconds": median gap rounded to a whole
number, "calls": count}`. The records may come in any order.

**Hints.** `statistics.pstdev`, `statistics.mean` and `statistics.median`. Sort the times before you take the gaps.
`ipaddress.ip_address(dst) in ipaddress.ip_network(ours)`. A mean of 0, when all calls are in the same second, must not
stop the program.

**What if** you reported every name that is called often? Kemi reads the news all evening, 45 times. You block the news
site, and the real beacon is one line in a list of twenty.

**What if** the attacker adds randomness to the gaps? Then the jitter rises, and with 0.1 you miss it. Real tools add
up to 20 or 50 percent. Then you look at other signs: a name that was registered last week, a computer that should
talk to almost nobody, calls at 3 in the morning. A hunt is a question, not a proof.

**This is a piece of the project.** The second half of `hunt.py`.
