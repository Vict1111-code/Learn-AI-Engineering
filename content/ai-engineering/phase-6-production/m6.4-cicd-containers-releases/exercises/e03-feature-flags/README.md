# E03. Feature flags for prompts and models

**Scenario.** You want to try a new prompt version on 5% of users, then 25%, then everyone, without a new deploy each time, and switch it off in seconds if answers get worse. A **feature flag** decides, for each request, which variant a user gets. The decision must be stable (the same user always gets the same variant at a given percentage, so their experience does not flip between replies), and some tenants must be able to opt in or out.

Only the Python standard library is needed (`hashlib`).

**Task.** In `solution.py`. A flag is a dict:

```python
{"name": "prompt-v8", "enabled": True, "percent": 25,
 "allow_tenants": ["kora-beta"], "deny_tenants": ["lumen"]}
```

- `bucket(flag_name, user_id)`: a number from 0 to 99: `int(sha256(f"{flag_name}:{user_id}").hexdigest(), 16) % 100`. Including the flag name means different flags put the same user in different buckets.
- `is_on(flag, tenant, user_id)`, in this order:
  1. `False` if the flag is not enabled (the kill switch beats everything);
  2. `False` if the tenant is in `deny_tenants`;
  3. `True` if the tenant is in `allow_tenants`;
  4. otherwise `True` if `bucket(...) < percent`.
  Missing keys mean `enabled` False, `percent` 0 and empty lists.
- `variant(flags, tenant, user_id, default)`: `flags` is a list of `(flag, value)` pairs checked in order; return the value of the first flag that is on, else `default`. (For example, the prompt version to use.)
- `share_on(flag, tenant, user_ids)`: the fraction of the given users for whom the flag is on, rounded to 3 places.

**What if** you used `random.random() < 0.25` on each request instead? A user would see the new prompt on one reply and the old one on the next, and your comparison of feedback between the groups would be meaningless, because nobody would be in just one group.
