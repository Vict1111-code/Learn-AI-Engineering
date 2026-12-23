# E02. The model to beat
**Scenario.** The churn team proudly reports "92% accuracy". Your manager asks one question: "What does a model that does nothing score?" You need honest baselines before any claim.

**Task.** Implement:

- `majority_class(y_train)`: the most frequent label (ties: the smallest label).
- `baseline_predict_classes(y_train, n)`: an array of `n` copies of the majority class.
- `mean_baseline(y_train, n)` and `median_baseline(y_train, n)`: arrays of `n` copies of the training mean / median (regression).
- `accuracy(y_true, y_pred)` and `mae(y_true, y_pred)`.
- `beats_baseline(model_score, baseline_score, higher_is_better=True, margin=0.0)`: `True` only when the model is better than the baseline by more than `margin` (use `<` direction for error metrics when `higher_is_better=False`).

**What if** the data is 92% non-churners? The majority baseline already scores 0.92 accuracy, so a "92% accurate" model has learned nothing. This is the most common false victory in machine learning.
