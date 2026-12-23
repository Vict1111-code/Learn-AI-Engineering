# Project: Leak-Proof Training Pipeline

## The real problem
A parcel company has a notebook that predicts late deliveries. It reports excellent results, and it failed in its first week. You suspect leakage. Rebuild it as a training pipeline that **cannot** leak, prove how much the old approach exaggerated, and leave behind a log that lets anyone repeat your best run.

## What you build
A folder `m1.6-leak-proof-pipeline/` in **your solutions repo**.

### Data
`make_data.py` generates a **synthetic** `parcels.csv` (seeded, at least 8,000 rows, 15 to 30% late) with at least: `parcel_id`, `created_at` (spread over six months), `distance_km`, `weight_kg`, `promised_hours`, `driver_id` (at least 800 values, some with real habits), `city` (at least 5 values, and one that appears **only in the last month**), `rain_mm` (about 10% missing) and `late`. Also include **one leaky column** that is only known after delivery, such as `complaint_calls`. State in the README that the data is synthetic.

### Part A: the broken version
`naive.py` reproduces the old notebook on purpose: it uses the leaky column, computes driver averages on all rows, scales before splitting, and uses a random split. Record its score.

### Part B: the leak-proof version
1. `features.py`: pure, typed functions that create at least four features, including one ratio and one time feature on a circle. A table in the README says, for **every** column used, when its value is known. The leaky column is excluded, with the reason.
2. `encoder.py`: your own `OutOfFoldTargetEncoder` with smoothing. It follows the scikit-learn interface: `fit`, `transform`, and a `fit_transform` that returns out-of-fold values.
3. `pipeline.py`: one scikit-learn `Pipeline` that takes **raw columns** and contains imputation with a missing flag, scaling, one-hot encoding that tolerates unknown cities, your encoder and the model.
4. **Split by time:** train on the first four months, validate on the fifth, and test on the sixth **once**.
5. Compare at least two models and at least three settings each on the validation month, with several seeds where the model is random.

### Part C: the evidence
1. `tracker.py` (your E04 code, extended with the git commit and library versions) logs every run to `runs.jsonl`, which you commit. At least 8 runs.
2. `leakage_report.md`: start from the leak-proof pipeline and add **one leak at a time** (leaky column, driver averages on all rows, random split instead of time split). Show the validation score for each and explain in a sentence why it moved. A leak that changes little is a finding too, so report it honestly.
3. `python train.py --run-id <id>` repeats any logged run and checks that the score matches.
4. The final pipeline is saved, and `predict.py` scores a small CSV that contains a missing value and an unknown city.

### Tests
At least 10 meaningful pytest tests, including: the encoder never uses a row's own fold; unknown categories and missing values are handled; changing the test month does not change the fitted pipeline; features do not modify their input; the split respects time; a logged run repeats exactly; and the saved pipeline gives the same predictions after loading.

## Out of scope
No deployment, no web service, no deep learning, no large hyperparameter search.

## Hints
- Write the test "changing the test month does not change the fitted pipeline" first. It catches most leaks by itself.
- A custom transformer should inherit from `BaseEstimator` and `TransformerMixin`, and set only its parameters in `__init__`.
- Log the validation score while exploring. The test month appears in the report once, at the end.
