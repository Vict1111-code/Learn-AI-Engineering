# Worked examples: CI/CD, containers and releases

## Example 1. Two Dockerfiles

| Line | Quick | Careful |
|---|---|---|
| Base | `FROM python` | `FROM python:3.12.8-slim-bookworm` |
| Dependencies | `COPY . .` then `pip install` | `COPY requirements.txt .`, `pip install`, then `COPY . .` |
| Secrets | `ENV OPENAI_API_KEY=...` | none; injected at run time |
| User | root | `USER 10001` |
| Start | `CMD python server.py` | `CMD ["gunicorn", "server:app"]` |
| Health | none | `HEALTHCHECK` calling `/health` |

**Scenario.** *"It works, why change it?"* The quick one rebuilds everything on every code change, ships a live key to anyone who can pull it, and cannot shut down cleanly. All three cost more than the twenty minutes the careful one takes.

## Example 2. Does the eval gate block the deploy?

```python
needs = {"test": [], "eval-gate": ["test"], "build": ["test"], "deploy": ["build"]}

def blocked_by(job, needs):
    """Every job that would be skipped if `job` failed."""
    out, frontier = set(), {job}
    while frontier:
        frontier = {j for j, n in needs.items() if set(n) & frontier} - out
        out |= frontier
    return sorted(out)

print("a failing eval gate blocks:", blocked_by("eval-gate", needs))
needs["deploy"] = ["build", "eval-gate"]
print("after the fix:", blocked_by("eval-gate", needs))
```

It prints:

```text
a failing eval gate blocks: []
after the fix: ['deploy']
```

**Scenario.** *The eval gate is red but the release went out.* Nothing depended on it. One line in the deploy job's `needs` fixes that.

## Example 3. Reading a canary

| Checkpoint | Canary requests | Error rate (canary vs base) | p95 (canary vs base) | Thumbs-down (canary vs base) | Decision |
|---|---|---|---|---|---|
| 1 | 60 | 3.3% vs 0.5% | 4.0 s vs 4.2 s | n/a | Hold: too few requests, under the 5% emergency line |
| 2 | 400 | 0.8% vs 0.5% | 4.2 s vs 4.3 s | 3% vs 4% | Hold: under 500 requests |
| 3 | 600 | 0.5% vs 0.5% | 4.1 s vs 4.2 s | 4% vs 4% | Promote |

**Scenario.** *Someone wants to roll back at checkpoint 1 because "errors are six times higher".* Two errors in 60 requests is not evidence yet; the emergency rule is there for a real crash, and the rules say wait.

## Example 4. A release record

| Field | Value |
|---|---|
| Time | 2027-01-06 13:55 |
| Image | `ghcr.io/kora/assist:v2.4.0-9f2c1d9` (digest recorded) |
| Prompts | `refund-v8`, `delivery-v3` |
| Model | `large-2026-11-04` (pinned) |
| Index | `kb-2026-12` |
| Config | `c42` |
| Eval gate | pass, report attached |

**Scenario.** *Complaints start at 14:20.* The record shows what changed at 13:55: the image, one prompt and the config, not the model or the index. Start with the prompt.
