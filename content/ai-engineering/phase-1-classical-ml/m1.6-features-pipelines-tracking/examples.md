# Worked examples: Features, pipelines and tracking

All data below is synthetic and generated with fixed seeds. Every number is the output of the matching lesson snippet.

## Example 1. One ratio beats a bigger model

Loan applications with income, debt and hour. Logistic regression on raw columns: test AUC 0.703. With the log of debt over income: 0.745. With the hour on a circle as well: 0.774. Boosted trees go from 0.755 to 0.757 with the same additions.

**Scenario.** A team plans to replace its logistic regression with boosting to gain five points. *What if they first ask a loan officer what matters?* Two features close the gap, and the bank keeps a model it can explain to the regulator.

## Example 2. A great model of nothing

120 rows, 5,000 random columns, labels that depend on none of them. Choosing the 20 best columns before cross-validation gives accuracy 0.867. The same steps inside a pipeline give 0.45.

**Scenario.** A lab reports a marker panel that predicts an illness with 87% accuracy. *What if the markers were chosen using all the patients?* The result will not repeat on the next group of patients. This is one of the first things a careful reviewer checks.

## Example 3. The city nobody trained on

A pipeline trained on Lagos, Abuja and Kano receives a customer from Enugu with no income. It produces a prediction: the unknown city becomes three zeros, the income is filled with the training median, and a flag records that it was missing.

**Scenario.** The company opens in a new city on Monday. *What if the encoder had raised an error instead?* Every applicant from that city would see a failure page, and the first report would come from an angry branch manager.

## Example 4. A useful column that made things worse

Late parcels with 1,500 drivers. Distance only: test AUC 0.678. Driver averages computed on the same rows: training 0.891, test 0.623. Out-of-fold averages with smoothing: training 0.701, test 0.691.

**Scenario.** A colleague shows you the 0.891 and asks to ship. *What do you ask for?* The test score, and how the driver column was computed. A gap of 27 points between training and test answers both questions.

## Example 5. Depth 8 "beats" depth 4

Over eight seeds, depth 4 averages 0.720 (from 0.680 to 0.765) and depth 8 averages 0.731 (from 0.705 to 0.780).

**Scenario.** Two engineers each run one setting once and argue about the result. *What if both had logged eight seeds?* They would see two overlapping ranges and a one-point difference in the averages, and spend the afternoon on something that matters.

## Example 6. The file that changed quietly

Changing one cell by 0.001 changes the data version stored with the run.

**Scenario.** A model that scored 0.84 on Tuesday scores 0.79 on Thursday with identical settings. *What if the tracker stores a data version?* You see at once that the data differs, instead of spending a night changing settings.
