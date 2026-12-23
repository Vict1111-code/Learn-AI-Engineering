# Worked examples: Trees, forests and boosting

All data below is synthetic and generated with fixed seeds.

## Example 1. Depth is a leash

1,200 rows, a simple rule with an interaction, 12% of labels flipped. Test accuracy by tree depth: depth 1 gives 0.762, depth 2 gives 0.845, depth 4 gives 0.843, depth 8 gives 0.83 and an unrestricted tree with 131 leaves gives 0.787 (training accuracy 1.0).

**Scenario.** The unrestricted tree prints a beautiful, enormous rule list. *What if you present it to the business?* They act on rules that are noise. Depth 2 or 3 matches the real signal and fits on a slide.

## Example 2. One tree versus 200

Over 15 fresh datasets, a single unrestricted tree averages 0.776 test accuracy and a 200-tree forest 0.869. The out-of-bag score on one dataset was 0.874 against a test score of 0.887.

**Scenario.** A team wants a validation set but has only 800 labelled rows. *What if they use the OOB score?* They get a close estimate for free, but they still keep a final test set aside for the one number they will report.

## Example 3. The XOR blind spot

Four kinds of rows: (0,0) is class 0, (0,1) class 1, (1,0) class 1, (1,1) class 0. Every possible first question leaves both sides at 50/50, so a greedy tree sees zero gain and stops at the root.

**Scenario.** Two fraud signals ("new device" and "large amount") matter only when they differ in a specific way. *What if you assume trees find all interactions?* They find the ones with a visible first split. Add an engineered feature that combines the two columns, or check with a different model type.

## Example 4. Boosting runs past its best point

Boosted trees on 700 training rows with 15% label noise: best validation log loss 0.425 at round 22. At round 400 training loss is 0.06 and validation loss is 0.574.

**Scenario.** The training curve looks perfect. *What if you pick rounds by it?* You ship a model that is overconfident exactly where it is wrong. Early stopping on a validation set chooses the round for you.

## Example 5. The forest that cannot count past 20

Trained on `y = 2x` for x between 0 and 10, a forest predicts 19.78 at x = 20, where the truth is 40. A linear model's mean error outside the range is 0.05; the forest's is 10.22.

**Scenario.** Demand doubles after a new contract. *What if the model is a forest?* It predicts the old ceiling. Guard inputs against the training range and combine a trend with the tree model.

## Example 6. Importance that lies

A column of random IDs gets 33% of a forest's impurity importance. Permutation importance on held-out rows says the ID is worth about nothing (-0.013) and the real signal is worth 0.208.

**Scenario.** A report says "customer ID number is the third most important factor in churn". *What if nobody checks?* It becomes a slide. Always confirm importance on held-out data.
