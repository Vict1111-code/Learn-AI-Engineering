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
