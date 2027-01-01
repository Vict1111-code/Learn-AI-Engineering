---
id: c02
title: "Pipelines: one object, no leaks"
minutes: 60
---

## In plain words

A baker follows one recipe card: sift, weigh, mix, bake, always in that order. If the baker tasted the customers' cakes to decide how much sugar the recipe needs, the recipe would be cheating. A pipeline is the recipe card for data. Every step that learns something, such as the middle value used to fill gaps or the average used for scaling, learns it from the training rows only, and is then applied the same way to new rows. Because it is one object, nobody can forget a step or run them in the wrong order. Remember: anything that learns from data goes inside the pipeline.

## Concept

Preparation steps learn from data too. An imputer learns medians, a scaler learns means, a feature selector learns which columns look useful. If they learn from rows that you later test on, your score is a fantasy. A **pipeline** ties the preparation steps and the model into one object with one `fit` and one `predict`. Fit it on training rows and every step learns from training rows only. Use it in production and the same steps run in the same order. You build a small one in Exercise E03.

## Deep dive

**Fit and transform are different verbs.** `fit` learns numbers from data and stores them. `transform` applies stored numbers. Training rows get `fit`, then `transform`. Test and production rows get `transform` only. You write this by hand in Exercise E01.

**Cross-validation needs a fresh pipeline per fold.** Give the whole pipeline to `cross_val_score`, not just the model. Each fold then clones it, fits it on the other folds and scores the held-out one. If you prepare the data first and cross-validate after, every fold has already seen the rest.

**How big is the damage?** For scaling, usually small. For anything that looks at the *labels*, such as feature selection or target encoding, it can turn random noise into a "great" model, as the example below shows. The habit costs nothing, so apply it to every step.

**Different columns, different steps.** `ColumnTransformer` sends numeric columns through one path and categories through another, then joins the results. Name the columns explicitly, so that a new column in the file does not slip into the model.

**Plan for surprises in production.** New data will contain a city you have never seen and a gap where there was none. `OneHotEncoder(handle_unknown="ignore")` turns an unknown value into all zeros instead of an error, and an imputer inside the pipeline fills the gap. Decide these cases on purpose and test them.

**Training and serving must match.** A frequent production bug is **training-serving skew**: preparation written once in a notebook and again, slightly differently, in the service. Saving the fitted pipeline as one file removes that whole family of bugs. Save the library versions next to it, because a pipeline saved with one scikit-learn version may not load, or may behave differently, in another. Only load such files from sources you trust: loading a pickle can run code.

**Tuning goes through the pipeline.** Settings of any step can be searched together (`logisticregression__C`, for example), and each candidate is scored without leaks.

## Technical example

First, what one leaked step can do. The labels here are unrelated to the 5,000 columns, so an honest score is about 0.5.

```python
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline

rng = np.random.default_rng(0)
X = rng.normal(size=(120, 5000))            # 5,000 columns of pure noise
y = np.tile([0, 1], 60)                     # labels unrelated to X: honest accuracy is about 0.5
folds = StratifiedKFold(5, shuffle=True, random_state=0)

chosen = SelectKBest(f_classif, k=20).fit(X, y).transform(X)     # wrong: this step saw every label
leaky = cross_val_score(LogisticRegression(), chosen, y, cv=folds)
pipe = make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression())
honest = cross_val_score(pipe, X, y, cv=folds)
print("selected before the split:", round(leaky.mean(), 3))
print("selected inside pipeline: ", round(honest.mean(), 3))
```

Running it prints:

```text
selected before the split: 0.867
selected inside pipeline:  0.45
```

Selecting the 20 "best" columns before splitting gives a cross-validated accuracy of 0.867 on pure noise. Nothing was learned: with 5,000 random columns and 120 rows, some match the labels by chance, and the selection step had already looked at the rows used for scoring. Inside the pipeline the score is 0.45, which with only 120 rows is ordinary scatter around 0.5.

Second, a pipeline that survives a missing value and an unknown city:

```python
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

train = pd.DataFrame({"income": [120.0, np.nan, 300.0, 90.0, 210.0, 150.0],
                      "city": ["Lagos", "Abuja", "Lagos", "Kano", "Abuja", "Kano"],
                      "late": [0, 1, 0, 1, 0, 1]})
prep = ColumnTransformer([
    ("num", make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler()), ["income"]),
    ("cat", OneHotEncoder(handle_unknown="ignore"), ["city"]),
])
model = make_pipeline(prep, LogisticRegression()).fit(train[["income", "city"]], train["late"])
new = pd.DataFrame({"income": [np.nan], "city": ["Enugu"]})      # missing value and a city never seen
print("columns after preparation:", prep.fit(train[["income", "city"]]).transform(new).shape[1])
print("prediction still works:", model.predict_proba(new).shape)
```

Running it prints:

```text
columns after preparation: 5
prediction still works: (1, 2)
```

The five columns are the income, a "was missing" flag, and one column for each of the three cities seen in training. "Enugu" was never seen, so all three city columns are zero, and the missing income is filled with the training median. The prediction works, and no special code is needed in the service.

## Real-life scenario

A health start-up trains on 40 clinics and reports 86% accuracy. Their notebook scales the data and picks the 30 best columns first, then cross-validates. What if a reviewer reruns it with those steps inside a pipeline? The score drops to 61%, close to the baseline. It is a painful afternoon, and far cheaper than finding out after a launch. The team adds a rule to their review checklist: *the object given to cross-validation must take raw columns.*

## Common mistakes

- Calling `fit_transform` on the test set.
- Selecting features, imputing or encoding before the split.
- Re-writing the preparation in the service instead of saving the pipeline.
- Letting an unknown category crash production.
- Saving a pipeline without recording the library versions.

## Check yourself

1. Which of these steps can leak: median imputation, one-hot encoding, dropping columns by name, choosing the 20 best columns? Which is the most dangerous?
2. Why was accuracy 0.867 on data with no signal at all?
3. What if you scale the full dataset once and then cross-validate only the model? Is it always a disaster? Is it ever right?
4. What happens to a city the encoder has never seen, and why is that better than an error?
