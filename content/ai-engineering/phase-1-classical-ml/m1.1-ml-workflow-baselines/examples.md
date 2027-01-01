# Worked examples: ML workflow and baselines

All data below is synthetic and generated with a fixed seed.

## Example 1. Doing nothing scores 87.6%

2,000 synthetic customers, each churning with probability 0.12. Actual churn share in the sample: 12.4%. Predicting "no churn" for everyone gives accuracy 0.876 and recall 0.

**Scenario.** A teammate's first model reports 89% accuracy. The honest reading is "2.4 points above doing nothing, and we have not yet checked whether it catches any churners". *What if you only reported accuracy?* The retention team would trust a list that may miss most of the customers it exists to find.

## Example 2. The same data, a different split, a different answer

600 synthetic loan applicants with about 20% defaults and a simple logistic regression. Across 30 different random 80/20 splits the test accuracy ran from about 77% to 88%, around a majority baseline of about 80%.

**Scenario.** The analyst who stopped at split number one could have reported either 77% (worse than doing nothing) or 88% (a triumph). *What if the board remembers the number?* Report a cross-validated mean with spread, and judge the model against the baseline within that spread.

## Example 3. Selecting features on everything

100 rows of pure noise, 5,000 columns, coin-flip labels. Choosing the 20 "best" columns using all rows and then cross-validating gives 94% accuracy. Doing the selection inside each training fold gives 67%, and since the true signal is zero even that is noise at this size.

**Scenario.** A genomics team has 80 patients and 20,000 measurements. *What if they select markers first and validate after?* They publish a diagnostic that fails on the next hospital's patients. The fix is a pipeline, so selection sees only the training fold.

## Example 4. Split by customer, not by row

One row per customer per month for 300 customers. A row-level split puts January of customer 17 in training and February in test. The model learns "customer 17 is loyal". Splitting by customer id keeps all of customer 17's rows on one side, and the score drops to what a new customer would experience. Exercise E03 reports exactly these overlaps.

## Example 5. Polynomial degree against error

Fitting noisy sine data with 30 training points: degree 1 gives training error 0.263 and test 0.290; degree 3 gives 0.107 and 0.095; degree 12 gives 0.071 and 41.156.

**Scenario.** Choosing by training error picks degree 12, the worst model on new data by a factor of about 400. *What if you ship it anyway?* Predictions between and beyond the training points swing wildly and nobody can explain why.

## Example 6. The lazy forecaster and a rule of thumb

2,000 synthetic customers of a data reseller. The more support calls a customer makes, the likelier they are to leave. Before any model, score two kinds of baseline: "everyone stays", and a rule a support manager might suggest: "more than k calls means churn".

```python
import numpy as np

rng = np.random.default_rng(7)
n = 2000
calls = rng.poisson(1.5, n)                      # support calls in 90 days
churn = rng.random(n) < 0.05 + 0.06 * calls      # more calls, more churn (synthetic)


def report(name, pred):
    acc = np.mean(pred == churn)
    recall = np.sum(pred & churn) / np.sum(churn)
    print(f"{name:<22} accuracy {acc:.3f}  recall {recall:.3f}")


print(f"churn share {churn.mean():.3f}")
report("everyone stays", np.zeros(n, dtype=bool))
for k in (2, 3, 4):
    report(f"more than {k} calls", calls > k)
```

It prints:

```text
churn share 0.140
everyone stays         accuracy 0.861  recall 0.000
more than 2 calls      accuracy 0.782  recall 0.366
more than 3 calls      accuracy 0.841  recall 0.140
more than 4 calls      accuracy 0.858  recall 0.054
```

**Scenario.** The "everyone stays" baseline is the most accurate line here and it finds no churner at all. Every rule is *less* accurate and yet finds some of them. A model must beat both kinds of baseline on the metric the retention team cares about, which is recall at a number of calls they can afford to make. *What if* the manager says the rule is good enough? At "more than 2 calls" it finds about a third of the leavers. If a model cannot clearly beat that, ship the rule, because everybody understands it.

## Example 7. A column that knows the answer

A churn table with four columns. One of them, `reason_code`, is filled in by the cancellation form, so it only exists for customers who already left. For each column, find the best rule that uses that column alone, and compare it with the majority baseline.

```python
import numpy as np

rng = np.random.default_rng(3)
n = 1000
y = (rng.random(n) < 0.15).astype(int)
cols = {
    "tenure_months": rng.integers(1, 60, n) - 8 * y,
    "monthly_spend": rng.normal(5000, 1500, n),
    "support_calls": rng.poisson(1 + y),
    "reason_code": np.where(y == 1, rng.integers(1, 6, n), 0),   # filled only for churners
}


def best_single_rule(x, y):
    best = 0.0
    for t in np.unique(x):
        for pred in (x > t, x <= t):
            best = max(best, np.mean(pred == y))
    return best


base = max(y.mean(), 1 - y.mean())
print(f"majority baseline {base:.3f}")
for name, x in cols.items():
    score = best_single_rule(x, y)
    flag = "  <- too good: check for leakage" if score > 0.99 else ""
    print(f"{name:<14} best one-rule accuracy {score:.3f}{flag}")
```

It prints:

```text
majority baseline 0.842
tenure_months  best one-rule accuracy 0.867
monthly_spend  best one-rule accuracy 0.842
support_calls  best one-rule accuracy 0.849
reason_code    best one-rule accuracy 1.000  <- too good: check for leakage
```

**Scenario.** Honest columns lift accuracy a little above the 0.842 baseline, or not at all. The leaked column gives a perfect rule. A perfect single column is almost never a discovery; it is usually a column written *after* the event you want to predict. *What if* the leak is weaker, say a column filled for 60% of churners? It no longer scores 1.000, so this screen misses it. Ask for each column: "would I know this value at the moment I must predict?"

## Example 8. The same customer on both sides

300 customers, 6 monthly rows each, and most customers behave the same way every month. The "model" here only looks up the customer's other rows in the training set. Compare a split by row with a split by customer.

```python
import numpy as np

rng = np.random.default_rng(11)
customers, months = 300, 6
loyal = rng.random(customers) < 0.7              # each customer's habit (synthetic)
cust = np.repeat(np.arange(customers), months)
# a customer usually behaves the same way every month
y = np.where(rng.random(customers * months) < 0.9, ~loyal[cust], loyal[cust]).astype(int)


def lookup_model(train, test):
    """Predict a test row from the same customer's training rows, else the majority."""
    majority = int(y[train].mean() > 0.5)
    seen = {}
    for i in train:
        seen.setdefault(cust[i], []).append(y[i])
    pred = [int(np.mean(seen[cust[i]]) > 0.5) if cust[i] in seen else majority for i in test]
    return np.mean(np.array(pred) == y[test])


rows = rng.permutation(len(y))
row_train, row_test = rows[:1440], rows[1440:]
ids = rng.permutation(customers)
grp_test_ids = set(ids[:60].tolist())
in_test = np.array([c in grp_test_ids for c in cust])
grp_train, grp_test = np.where(~in_test)[0], np.where(in_test)[0]

shared = len(set(cust[row_train]) & set(cust[row_test]))
print(f"row split:   {shared} customers on both sides, accuracy {lookup_model(row_train, row_test):.3f}")
shared = len(set(cust[grp_train]) & set(cust[grp_test]))
print(f"group split: {shared} customers on both sides, accuracy {lookup_model(grp_train, grp_test):.3f}")
```

It prints:

```text
row split:   228 customers on both sides, accuracy 0.867
group split: 0 customers on both sides, accuracy 0.658
```

**Scenario.** With a row split, 228 of the 300 customers have rows in both sets, and the look-up model scores 0.867 without learning anything general. With a group split no customer is shared, and the same model falls to the majority rate. The second number is what a brand-new customer will get. *What if* the business only ever scores existing customers? Then a split by time (train on months 1 to 4, test on 5 and 6) is the honest one, not a split by customer. Split the way the model will be used.

## Example 9. Five folds tell you more than one

40 noisy points from a sine wave, and polynomials of degree 1, 3 and 12. Each degree is trained five times, each time leaving out a different fifth of the points, and scored on the fifth it did not see.

```python
import numpy as np
from numpy.polynomial import Polynomial

rng = np.random.default_rng(0)
x = rng.uniform(0, 1, 40)
y = np.sin(2 * np.pi * x) + rng.normal(0, 0.3, 40)
folds = np.array_split(rng.permutation(40), 5)

for degree in (1, 3, 12):
    train_err, val_err = [], []
    for k in range(5):
        val = folds[k]
        tr = np.concatenate([folds[j] for j in range(5) if j != k])
        p = Polynomial.fit(x[tr], y[tr], degree)
        train_err.append(np.mean((p(x[tr]) - y[tr]) ** 2))
        val_err.append(np.mean((p(x[val]) - y[val]) ** 2))
    print(f"degree {degree:>2}: train {np.mean(train_err):.3f}  "
          f"validation {np.mean(val_err):.3f} +- {np.std(val_err):.3f}")
```

It prints:

```text
degree  1: train 0.368  validation 0.398 +- 0.177
degree  3: train 0.097  validation 0.129 +- 0.049
degree 12: train 0.078  validation 0.200 +- 0.044
```

**Scenario.** Degree 1 is bad on training and validation data alike: it underfits. Degree 12 has the lowest training error and a worse validation error than degree 3: it overfits. The `+-` is the spread over the five folds; read it before you call a winner. *What if* you had used only one fold? Degree 1's validation error moves by 0.177 from fold to fold, so one unlucky fold could make it look almost as good as degree 12. The mean over folds, with its spread, is the number to report.
