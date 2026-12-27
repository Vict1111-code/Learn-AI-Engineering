# Worked examples: MLOps

## Example 1. What a run must record

| Recorded | Without it |
|---|---|
| Parameters | You know the score, not the settings that produced it |
| Data fingerprint | You cannot tell whether two models saw the same data |
| Code version | Rerunning today's code may not give last month's model |
| Seed and library versions | Two runs of "the same" setup give different results |
| Metrics on named datasets | "0.86" means nothing without "on which data" |

**Scenario.** *"We'll just keep the best model file."* A file alone answers none of the questions in an incident review. A run record answers all of them for a few lines of logging.

## Example 2. Same data, different order

```python
import hashlib, json

def fingerprint(rows):
    return hashlib.sha256("\n".join(sorted(json.dumps(r, sort_keys=True) for r in rows)).encode()).hexdigest()[:12]

a = [{"id": 1, "team": "billing"}, {"id": 2, "team": "returns"}]
b = list(reversed(a))
c = [{"id": 1, "team": "billing"}, {"id": 2, "team": "delivery"}]
print(fingerprint(a) == fingerprint(b), fingerprint(a) == fingerprint(c))
```

It prints:

```text
True False
```

Order does not change the fingerprint; one changed label does.

## Example 3. Choosing a drift threshold from normal weeks

```python
normal_oov = [0.000, 0.001, 0.000, 0.002]
normal_psi = [0.004, 0.011, 0.007, 0.009]
print("highest normal OOV:", max(normal_oov), " highest normal PSI:", max(normal_psi))
oov_alarm, psi_alarm = 0.02, 0.1
print("margin over normal: OOV x", round(oov_alarm / max(normal_oov)), " PSI x", round(psi_alarm / max(normal_psi)))
```

It prints:

```text
highest normal OOV: 0.002  highest normal PSI: 0.011
margin over normal: OOV x 10  PSI x 9
```

Both alarms sit well above anything seen in normal weeks, so they stay quiet until something real changes.

## Example 4. Reading a gate decision

| Candidate | Golden | Recent | Gate says |
|---|---|---|---|
| Current model (v1) | 0.78 | 0.64 | (baseline) |
| Last 3 weeks | 0.86 | 0.89 | promote |
| Last week only | 0.71 | 0.91 | refuse: forgot older cases |
| Noisy labels | 0.80 | 0.60 | refuse: worse on recent data |

**Scenario.** *"The last-week model is the best on new tickets, ship it."* It is 7 points worse on the golden set, which covers billing, delivery and returns as they still are. Customers with ordinary problems would pay for the gain on app tickets.
