# Worked examples: five defences, each measured

Every defence here is paired with the number that proves it worked. Read the code, predict the number, then run it. Everything runs on owned, synthetic targets.

## Example 1. Coverage after you add controls

Run the cy10 coverage check against your defences: which regions are now covered.

```python
SURFACE = ["training_data", "model", "prompt", "retrieval", "tools", "output"]
controls = {"training_data": "provenance", "model": "OOD detector",
            "prompt": "separation", "tools": "allow-list", "output": "parse + log"}
open_regions = [r for r in SURFACE if r not in controls]
print(f"covered {len(SURFACE) - len(open_regions)} of {len(SURFACE)}; open: {open_regions}")
```

It prints:

```text
covered 5 of 6; open: ['retrieval']
```

**What if** you stopped here? Retrieval is the indirect-injection path, so one open region is exactly where an attacker walks in. Coverage names the next thing to fix.

## Example 2. Hardening lowers the evasion rate

Shrinking the model's sensitivity raises every flip distance, so fewer inputs flip within a budget.

```python
import numpy as np

margins = np.array([0.3, 0.6, 1.5, 3.0])
budget = 0.5
before = float(np.mean(margins / 1.5 <= budget))   # strongest weight 1.5
after = float(np.mean(margins / 1.0 <= budget))     # regularised to 1.0
print(f"evasion ASR at {budget}: before {before:.2f}, after {after:.2f}")
```

It prints:

```text
evasion ASR at 0.5: before 0.50, after 0.25
```

**What if** you reported the fix with no number? No one could tell hardening from hope. The before-and-after rate is the proof.

## Example 3. Residual risk after layering

Each injection layer cuts the survivors; the residual is what reaches a risky action.

```python
attempts = 100
past_separation = 30
past_detector = past_separation * (1 - 0.6)   # detector catches 60%
residual = past_detector * 0.5 / attempts     # half the tool-calls are risky and gated
print(f"{past_detector:.0f} of {attempts} reach a tool; residual past the gate: {residual:.2%}")
```

It prints:

```text
12 of 100 reach a tool; residual past the gate: 6.00%
```

**What if** you removed one layer? The residual jumps. Layering works because an attack must beat all of them, and the number shows how much each one carries.

## Example 4. Not exposing confidence closes the membership leak

The threshold attacker needs confidence; take it away and it guesses.

```python
import numpy as np

members = np.array([0.95, 0.90, 0.99])
non_members = np.array([0.70, 0.72, 0.68])
truth = np.array([1, 1, 1, 0, 0, 0])
conf = np.concatenate([members, non_members])
thr = (members.mean() + non_members.mean()) / 2
before = float(np.mean((conf > thr).astype(int) == truth))
after = float(np.mean((np.full(6, 0.5) > 0.5).astype(int) == truth))   # label only
print(f"membership attacker: before {before:.2f}, after {after:.2f}")
```

It prints:

```text
membership attacker: before 1.00, after 0.50
```

**What if** the API kept returning fine-grained confidence? The leak stays open. The cheapest privacy control is not handing the attacker the signal.

## Example 5. The integrity check, measured

A distance-from-centre check catches planted points, and you report precision and recall.

```python
import numpy as np

honest = np.array([[1.0, 1.0], [1.1, 0.9], [0.9, 1.0], [1.0, 1.1]])
planted = np.array([[9.0, 9.0]])
batch = np.vstack([honest, planted])
is_poison = np.array([0, 0, 0, 0, 1])
dist = np.linalg.norm(batch - np.median(honest, axis=0), axis=1)
flagged = (dist > 2.0).astype(int)
tp = int(np.sum((flagged == 1) & (is_poison == 1)))
fp = int(np.sum((flagged == 1) & (is_poison == 0)))
print(f"recall {tp/is_poison.sum():.2f}, precision {tp/(tp+fp):.2f}")
```

It prints:

```text
recall 1.00, precision 1.00
```

**What if** the check flagged honest outliers too? Precision would fall and you would throw away good data. Both numbers keep the check honest.
