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
