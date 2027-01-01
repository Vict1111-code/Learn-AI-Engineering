# E08. Is the canary really worse?

**Scenario.** At 10:00 the new release of Kora Assist takes 5% of traffic. At 10:05 the dashboard shows 2 errors in 60 canary requests (3.3%) against 0.5% for the rest, and someone in the chat writes "six times more errors, roll it back!". At 11:00 it shows 12 errors in 600 (2.0%) against 0.5% in 11,400, and the chat is quiet. Which of the two is evidence? You write the small piece of statistics that every canary judge needs: how big is the gap, and is it bigger than chance would explain?

Only the Python standard library is needed (`math`).

**Task.** In `solution.py`. A group is a pair `(errors, requests)`.

- `rate(group)`: `errors / requests`, or `0.0` when there are no requests.
- `z_score(base, canary)`: the **two-proportion z statistic** for "the canary's error rate is higher": with the pooled rate `p = (e1 + e2) / (n1 + n2)`, it is `(r2 - r1) / sqrt(p * (1 - p) * (1/n1 + 1/n2))`, rounded to 2 places, where `r1, r2` are the two rates. Return `0.0` if either group has no requests or if `p` is 0 or 1.
- `verdict(base, canary, max_increase=0.01, z_needed=2.0, min_requests=500)`:
  1. `"hold"` if the canary has fewer than `min_requests` requests;
  2. `"promote"` if the canary's rate is at most `max_increase` above the baseline's;
  3. `"rollback"` if it is more than that **and** `z_score >= z_needed`;
  4. otherwise `"hold"`: the gap is big but could still be chance, so wait for more traffic.
- `requests_needed(base_rate, increase, z=2.0)`: roughly how many canary requests you need before an increase of `increase` (for example 0.01 for one point) stands out: `ceil(2 * z**2 * p * (1 - p) / increase**2)` with `p = base_rate + increase / 2`.

**Why this is a piece of the project.** The project's `canary.py` waits for 500 requests before judging, and stops a crash early. This exercise shows where such numbers come from, so you can defend them in `RELEASE.md` instead of copying them.

**What if** you give the canary only 1% of traffic? It then needs about five times longer than at 5% to reach the same number of requests. Small canaries are safe but slow; choose the share from how fast you need an answer.

**What if** you check the dashboard every minute and roll back the first time the z score passes 2? Looking many times raises the chance of a false alarm. Fix the checkpoints in advance, and keep a separate, much higher emergency line for a real crash.
