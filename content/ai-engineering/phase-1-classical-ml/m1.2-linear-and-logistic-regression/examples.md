# Worked examples: Linear and logistic regression

All data below is synthetic and generated with fixed seeds.

## Example 1. R2 of 0.92 on a curve

50 points from `y = x^2 / 3` plus noise, fitted with a straight line: R2 = 0.922. The residuals average +1.3 in the first third of the range, -2.6 in the middle and +1.38 in the last third.

**Scenario.** A delivery-time model that is too slow in the city centre and too fast on highways. *What if you only report R2?* Dispatch trusts a model that is systematically wrong in a predictable pattern. A residual plot shows it in seconds.

## Example 2. Two copies of the same feature

Distance in km and a second near-copy with tiny noise. Across 200 resamples, ordinary least squares gives the first weight anywhere from about -8.8 to 11.0 (standard deviation 3.42); ridge with alpha 1 gives 0.05. The sum of the two weights is stable under both (about 0.06), so predictions look the same.

**Scenario.** A rent model with area in square metres and square feet. *What if a manager reads the weights?* "Bigger flats are cheaper per square foot" is nonsense produced by cancelling coefficients.

## Example 3. Probability is not odds

Log-odds of -2 is a probability of 0.119. Add 0.69 to the log-odds and the probability becomes 0.212. The odds ratio is 1.99, but the probability only rose by a factor of 1.78.

**Scenario.** "Each missed repayment doubles default risk" is true of the odds, not the probability. *What if two misses are treated as quadrupled risk?* Odds quadruple (to about 0.54), giving a probability of about 35%, not 48%.

## Example 4. The best threshold is not 0.5

A logistic model on 1,500 held-out applicants (255 defaulters). With a false negative costing 10 and a false positive costing 1:

| threshold | false positives | false negatives | cost | accuracy |
| --- | --- | --- | --- | --- |
| 0.5 | 39 | 165 | 1,689 | 0.864 |
| 0.2 | 266 | 68 | 946 | 0.777 |
| 0.1 | 532 | 24 | 772 | 0.629 |
| 0.05 | 782 | 9 | 872 | 0.473 |

The base rate says "approve everybody" scores 0.83 accuracy. The cheapest threshold has accuracy far below that. *What if the lender only watched accuracy?* They would keep 0.5 and pay about 119% more in losses than at threshold 0.1.

## Example 5. Unstable gradient descent

Logistic regression with learning rate 0.5 and an L2 strength of 50 oscillates and blows up, because `lr * l2 = 25` is far above the stability limit of 2. Dropping the learning rate to 0.01 makes it converge. Exercise E03 warns about this.

**Scenario.** A teammate adds a big penalty to "make it safer" and the training loss turns into `nan`. *What if you suspect the data?* Check the step size first.

## Example 6. Read the residuals, not only R2

60 synthetic delivery times that grow like a curve with distance, fitted with a straight line. Then the residuals (truth minus prediction) are averaged over the short, middle and long thirds of the trips.

```python
import numpy as np

rng = np.random.default_rng(1)
x = np.sort(rng.uniform(0, 10, 60))               # distance in km (synthetic)
y = x ** 2 / 3 + rng.normal(0, 1.5, 60)           # minutes: the true shape is a curve

A = np.column_stack([np.ones_like(x), x])
w, *_ = np.linalg.lstsq(A, y, rcond=None)
resid = y - A @ w
r2 = 1 - np.sum(resid ** 2) / np.sum((y - y.mean()) ** 2)
print(f"line: minutes = {w[0]:.2f} + {w[1]:.2f} * km,  R2 = {r2:.3f}")
for name, part in zip(["short trips", "middle trips", "long trips"], np.array_split(resid, 3)):
    print(f"{name:<13} mean residual {part.mean():+.2f}")
```

It prints:

```text
line: minutes = -6.38 + 3.45 * km,  R2 = 0.933
short trips   mean residual +1.03
middle trips  mean residual -2.49
long trips    mean residual +1.46
```

**Scenario.** R2 is above 0.9, which sounds excellent. The residuals say the line is too slow on short and long trips and too fast in the middle, every time. A pattern in the residuals means the shape is wrong, whatever R2 says. Add a squared distance column, or use a model that can bend. *What if* a customer on a 12 km trip is quoted from this line? The line keeps rising slowly while the real times rise faster, so the quote is too short and the customer is angry. The residual pattern warned you.

## Example 7. Two copies of one feature: OLS against ridge

Distance in km from two systems that agree to within 0.1 km. Fit 200 bootstrap resamples with plain least squares (`alpha 0`) and with ridge (`alpha 1`), and watch the first weight and the sum of both weights.

```python
import numpy as np

rng = np.random.default_rng(5)
n = 60
km = rng.uniform(1, 20, n)
km_copy = km + rng.normal(0, 0.1, n)              # the same distance from a second system
minutes = 5 + 3 * km + rng.normal(0, 2, n)
X = np.column_stack([km, km_copy])


def fit(X, y, alpha):
    A = np.column_stack([np.ones(len(y)), X])
    P = np.eye(A.shape[1])
    P[0, 0] = 0                                   # never shrink the intercept
    return np.linalg.solve(A.T @ A + alpha * P, A.T @ y)


for alpha in (0.0, 1.0):
    first, total = [], []
    for b in range(200):
        idx = rng.integers(0, n, n)
        w = fit(X[idx], minutes[idx], alpha)
        first.append(w[1])
        total.append(w[1] + w[2])
    print(f"alpha {alpha}: first weight {np.mean(first):+.2f} +- {np.std(first):.2f}, "
          f"sum of both {np.mean(total):.2f} +- {np.std(total):.2f}")
```

It prints:

```text
alpha 0.0: first weight +9.82 +- 3.48, sum of both 3.04 +- 0.04
alpha 1.0: first weight +2.83 +- 0.57, sum of both 3.04 +- 0.05
```

**Scenario.** Under least squares the first weight jumps around by more than 3 minutes per km from resample to resample, and the second weight jumps the other way to make up for it. The sum is always about 3, which is the real effect of distance. Ridge keeps the sum and makes each weight steady. *What if* somebody reads the least squares weights aloud in a meeting? "Each km on system A adds 10 minutes and each km on system B removes 7" is nonsense. Drop one of the copies, or use ridge, before anyone reads a weight.

## Example 8. Doubling the odds is not doubling the risk

A new applicant starts at log-odds -2. Each missed repayment adds `log(2)` to the log-odds, which doubles the odds. What happens to the probability?

```python
import math


def prob(log_odds):
    return 1 / (1 + math.exp(-log_odds))


start = -2.0                                      # log-odds of default for a new applicant
coef = math.log(2)                                # one missed repayment doubles the odds
for misses in range(4):
    z = start + misses * coef
    p = prob(z)
    label = "miss" if misses == 1 else "misses"
    print(f"{misses} {label}: log-odds {z:+.2f}  odds {p / (1 - p):.3f}  probability {p:.3f}")
```

It prints:

```text
0 misses: log-odds -2.00  odds 0.135  probability 0.119
1 miss: log-odds -1.31  odds 0.271  probability 0.213
2 misses: log-odds -0.61  odds 0.541  probability 0.351
3 misses: log-odds +0.08  odds 1.083  probability 0.520
```

**Scenario.** The odds double every line: 0.135, 0.271, 0.541, 1.083. The probability does not: 0.119, 0.213, 0.351, 0.520. Near zero the two look alike, but as the probability grows, doubling the odds adds less and less. A weight is a statement about odds. *What if* a report says "three misses means eight times the risk"? The odds are eight times larger, but the probability went from about 12% to 52%, about 4.4 times. Say "odds" when you mean odds.

## Example 9. A threshold table with real costs

1,500 synthetic applicants and a model's probabilities. A missed defaulter costs 10 and a wrongly refused good applicant costs 1. Count both kinds of mistake at five thresholds.

```python
import numpy as np

rng = np.random.default_rng(2)
n = 1500
score = rng.normal(-1.8, 1.2, n)                  # a model's log-odds for 1,500 applicants
p = 1 / (1 + np.exp(-score))
y = rng.random(n) < p                             # who really defaulted (synthetic)
COST_FN, COST_FP = 10, 1                          # a missed defaulter costs ten refusals

print(f"defaulters {y.sum()} of {n}")
for t in (0.5, 0.3, 0.2, 0.1, 0.05):
    flag = p >= t
    fp = int(np.sum(flag & ~y))
    fn = int(np.sum(~flag & y))
    acc = np.mean(flag == y)
    print(f"t={t:<4}  FP {fp:>4}  FN {fn:>3}  cost {fp * COST_FP + fn * COST_FN:>5}  accuracy {acc:.3f}")
```

It prints:

```text
defaulters 256 of 1500
t=0.5   FP   35  FN 202  cost  2055  accuracy 0.842
t=0.3   FP  163  FN 131  cost  1473  accuracy 0.804
t=0.2   FP  339  FN  89  cost  1229  accuracy 0.715
t=0.1   FP  673  FN  34  cost  1013  accuracy 0.529
t=0.05  FP  971  FN   5  cost  1021  accuracy 0.349
```

**Scenario.** Threshold 0.5 has the best accuracy and the highest cost. Cost falls as the threshold goes down to 0.1, then rises again at 0.05 because refusals start to pile up. In the project you search every threshold like this on validation data, then open the test set once. *What if* a missed defaulter only costs 3? Recompute the table: among these five the cheapest is now 0.3 (cost 556). The best threshold is a property of the costs, not of the model.
