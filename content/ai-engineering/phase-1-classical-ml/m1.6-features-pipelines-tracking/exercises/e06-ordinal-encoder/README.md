# E06. Categories that have an order

**Scenario.** A microfinance bank in Ibadan asks each applicant for their education level (primary, secondary, tertiary) and how they rate their last loan experience (poor, fair, good). These values have an **order**, so one number per column keeps more meaning than three one-hot columns. But the order must be yours. Sorted alphabetically, the ratings become "fair, good, poor", so "poor" gets the highest number, and the model learns from a scale that means nothing.

**Task.** Implement a class `OrdinalEncoder`, NumPy and stdlib only. Text is always cleaned with `str(v).strip().lower()` before use; `None` and float `nan` are *missing*.

- `OrdinalEncoder(order, unknown=-1.0)`: `order` lists the values from lowest to highest. Clean them and keep them in `self.order`. Raise `ValueError` if the list is empty, contains a missing value, or has two values that are equal after cleaning.
- `fit(values)`: this encoder learns nothing from data, but it **checks** the training values: raise `ValueError` if a value (other than a missing one) is not in the order, and name the values in the message. Such a value is almost always a typo in the data or in your order. Return `self`.
- `transform(values)`: a float array. A value in the order gets its position (`0.0`, `1.0`, ...). A missing value gets `nan`, so that the imputer of the pipeline can fill it. Any other value gets `unknown`. Raise `RuntimeError` if `fit` was not called.
- `inverse(codes)`: the names back. `nan` gives `None`; any code that is not a whole number in range gives `"(unknown)"`.

**Why this is a piece of the project.** The Leak-Proof Training Pipeline must handle a value it never saw and a missing value without special code. Here an unseen value gets a code of its own, and a missing value stays missing for the next step.

**What if** you let `fit` accept any value silently? A file where somebody typed "fiar" trains fine, those rows get the unknown code, and the model learns that the unknown code means something. The error in `fit` costs you one minute today instead of a confusing model next month.

**What if** the order is not really a scale? "Lagos < Abuja < Kano" has no meaning, and the model will still use it as one. Use an ordinal code only when "higher" means something.

*Adapted from the 01 Edu subject [Machine Learning Pipeline, exercise 4](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/machine-learning-pipeline), rewritten for this course.*
