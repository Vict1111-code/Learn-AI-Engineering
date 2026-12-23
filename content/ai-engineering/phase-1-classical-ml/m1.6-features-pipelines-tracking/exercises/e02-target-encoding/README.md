# E02. Target encoding without cheating
**Scenario.** A delivery company predicts late parcels. `driver_id` has hundreds of values, too many for one column each. Target encoding replaces each driver with their average late rate. It is powerful, and it is one of the easiest ways to leak the answer into the features.

**Task.** Implement, for a list of categories and a 0/1 (or numeric) target:

- `fit_encoding(cats, y, smoothing=10.0)`: return `(mapping, global_mean)`. For a category with `n` rows and mean `m`, store `(n * m + smoothing * global_mean) / (n + smoothing)`. Rare categories are pulled toward the global mean.
- `apply_encoding(cats, mapping, global_mean)`: a float array; categories that were not seen get `global_mean`.
- `out_of_fold_encoding(cats, y, folds, smoothing=10.0)`: `folds` gives a fold number per row. Encode the rows of each fold with a mapping fitted on **all the other folds only** (including the global mean). Return a float array.

**What if** you encoded the training rows with a mapping fitted on those same rows? A driver with one parcel would be encoded by that parcel's own outcome. The model would learn to trust a column that contains the answer, look excellent in training, and fail on new parcels.
