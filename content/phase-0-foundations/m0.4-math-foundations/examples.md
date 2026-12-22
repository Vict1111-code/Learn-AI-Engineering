# Worked examples: Math foundations

## Example 1. A linear layer by hand

`X = [[1, 2], [3, 4]]` (2 orders, 2 features), `W = [[1, 0, 1], [0, 1, 1]]`, `b = [10, 20, 30]`.

- `X @ W` = `[[1, 2, 3], [3, 4, 7]]`
- add `b` = `[[11, 22, 33], [13, 24, 37]]`

**Scenario.** Features are (distance in km, number of stops). Column 1 of `W` says "cost depends on distance only", column 2 "time depends on stops only", column 3 "risk depends on both". *What if you swap X and W?* With 2 x 2 and 2 x 3 shapes the error is immediate; with square shapes you would get a plausible wrong answer.

## Example 2. Checking a gradient

`f(x) = x₀² + 3x₀ + x₁²`. By hand: `∇f = (2x₀ + 3, 2x₁)`. At `x = (1, -2)` that is `(5, -4)`. A numerical check gives `(5.0000, -4.0000)` to many decimals. If your formula had `2x₀` and forgot the 3, the check would show `(2, -4)` against `(5, -4)` and point straight at the first coordinate.

## Example 3. The fraud filter, in people

Out of 100,000 transactions: 500 fraud, 99,500 honest. The filter flags 450 frauds and 995 honest ones, 1,445 flags. A flag is fraud with probability 450 / 1,445 ≈ 31%. If the bank freezes every flagged account, 69% of frozen customers are innocent.

**What would a sensible bank do?** Send an SMS confirmation instead of freezing, then freeze only if there is no reply, or if a second independent signal also fires (two flags raise the posterior sharply: this is `update_many` in the exercise).

## Example 4. A learning rate that explodes

```python
import numpy as np
x = np.array([1.0, 2.0, 3.0, 4.0]); y = 2 * x + 1
for lr in (0.01, 0.1, 0.5):
    w = b = 0.0
    for _ in range(50):
        err = w * x + b - y
        w -= lr * 2 * (err @ x) / 4
        b -= lr * 2 * err.mean()
    print(lr, round(w, 3), round(b, 3))
```

Run it. With `lr = 0.01` the answer is close but not converged; with `0.1` it is close; with `0.5` the numbers explode. Scale the inputs first and the same rate becomes safe: that is the reason the project makes you standardise.
