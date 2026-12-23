# Worked examples: Evaluation and error analysis

All data below is synthetic and generated with fixed seeds. Every number is the output of the matching lesson snippet.

## Example 1. The 95% accurate model that finds nothing

Test set: 8,000 rows, 416 of them positive (5.2%). Predicting "never flag" gives accuracy 0.948, precision 0 and recall 0. A real model at threshold 0.5 scores accuracy 0.952, precision 0.647 and recall 0.180.

**Scenario.** A fraud lead hears "95% accurate" and approves the launch. *What if the team had also reported recall?* The lead would have seen that 82% of fraud passes through at the default threshold, and asked for a lower one.

## Example 2. One model, four thresholds

Same model, same data. Threshold 0.5 gives F1 0.282; threshold 0.2 gives precision 0.358, recall 0.502 and F1 0.418; threshold 0.1 gives recall 0.683 but precision 0.241 and F1 0.356. ROC AUC is 0.88 and average precision is 0.392 whatever threshold you pick.

**Scenario.** Operations can review 100 alerts a day. *What if you set the threshold from the model's F1 alone?* You might produce 400 alerts. Choose the threshold from the review capacity and the cost of a miss, then report the precision and recall you get there.

## Example 3. Same AUC, very different probabilities

Three models score ROC AUC 0.808, 0.817 and 0.821. Their Brier scores are 0.219, 0.175 and 0.173, and their expected calibration errors 0.184, 0.023 and 0.009. The raw boosted model gave scores of 0.9 or higher to 2,154 of 6,000 rows (mean score 0.984), but only 79.3% of those were positive.

**Scenario.** A lender prices loans from the probability. *What if it ships the raw boosted model because "AUC is fine"?* It sells its cheapest rate to applicants who default about one time in five, not the roughly one in sixty the score implies.

## Example 4. How wide is "0.84"?

A model with true accuracy 0.84 scored on 100, 400 and 2,000 rows gave 0.830, 0.843 and 0.839, with 95% interval widths of 0.140, 0.070 and 0.034.

**Scenario.** A teammate says "we hit 0.83 on the pilot data" (100 rows). *What if you plan the launch around that number?* The honest range is 0.76 to 0.90, which includes results that would fail your target and results that would beat it.

## Example 5. Overlapping intervals, clear winner

Model A scores 0.762 and model B 0.808 on the same 500 rows. Separate intervals: A [0.722, 0.796], B [0.77, 0.84], which overlap. The paired interval for the difference is [0.018, 0.074].

**Scenario.** A review meeting stalls because "the intervals overlap". *What if the team compares the models row by row instead?* B wins consistently on the rows where the two disagree, so the gain is real. The size is still uncertain, so the team writes down the interval, not the point estimate.

## Example 6. The region that hides in the average

Overall accuracy 0.828. By region: north 0.850 (916 rows), south 0.838 (587), east 0.809 (388), west 0.642 (109). West is 5.4% of the rows and 11.3% of the errors.

**Scenario.** Complaints arrive from the west region and the dashboard shows 0.828. *What if nobody slices the metric?* The complaints are dismissed as anecdotes while a real, fixable problem (too little west data to learn a reversed rule) continues.
