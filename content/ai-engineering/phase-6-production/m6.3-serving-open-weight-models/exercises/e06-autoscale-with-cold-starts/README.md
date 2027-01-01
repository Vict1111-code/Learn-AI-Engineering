# E06. Autoscaling when a new GPU takes minutes to wake up

**Scenario.** Kora's model server runs on rented GPUs. Each replica can hold 32 requests in flight, and the team wants replicas about 60% busy, so a burst has room. An autoscaler watches the load every minute and adds or removes replicas, like Kubernetes' Horizontal Pod Autoscaler. Two things make GPUs harder than web servers: a new replica needs **minutes** to start (a GPU, the container, tens of gigabytes of weights), and removing one too early means ordering it again five minutes later. You write the scaler and a minute-by-minute simulation, and use it to choose a warm minimum for Monday mornings.

Only the Python standard library is needed (`math`).

**Task.** In `solution.py`.

- `desired_replicas(current, utilization, target, min_r, max_r, tolerance=0.1)`: the Kubernetes rule. If `utilization / target` is within `tolerance` of 1, keep `current`. Otherwise `ceil(current * utilization / target)`; subtract a tiny `1e-9` before rounding up, because in floating point `10 * 0.66 / 0.6` is `11.000000000000002` and would become 12. Then clamp the answer to `[min_r, max_r]`.
- `simulate(load, capacity, target, start, min_r, max_r, cold_start, cooldown)`: `load[t]` is the number of requests in flight in minute `t`. Begin with `start` ready replicas. In each minute `t`, in this order:
  1. Replicas ordered for minute `t` become ready.
  2. Record the number of ready replicas. The minute is **overloaded** if the load is above `ready * capacity`.
  3. Let `total` be ready plus still-starting replicas, and compute `want = desired_replicas(total, load / (total * capacity), target, min_r, max_r)`. Counting the starting ones stops the scaler from ordering the same replicas again every minute.
  4. If `want > total`, order `want − total` replicas; they become ready in minute `t + cold_start`. This resets the low count below.
  5. If `want < total`, add one to a count of low minutes. When it reaches `cooldown`, remove ready replicas down to `want` (never below 0 ready) and reset the count. If `want == total`, reset the count.
  - Return `{"ready": [ready per minute], "overloaded_steps": n, "replica_steps": sum of ready per minute}` (the last number is what you pay for).

**Why this is a piece of the project.** The project's plan has a replica count for the peak and a warm minimum. This simulation turns both into numbers: how many overloaded minutes a given minimum costs you on Monday morning, and how many GPU-minutes it costs the rest of the time.

**What if** the cooldown were one minute? A load that goes up and down every minute would remove replicas on the quiet minute and need them again on the busy one, but each takes minutes to come back. The service would be short of capacity at exactly the busy minutes. Scale up fast, scale down slowly.

**What if** you cannot afford a warm minimum big enough for every spike? Send the overflow to a hosted API while new replicas start (lesson 5). A few minutes of API prices a week is often cheaper than two GPUs that wait all week for Monday at 9.

*Adapted from the 01 Edu subject [orchestrator](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/14-Cloud-DevOps/orchestrator), rewritten for this course.*
