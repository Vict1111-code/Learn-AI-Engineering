# E07. Five numbers and the means that matter

**Scenario.** A cocoa cooperative in Ondo State grades every batch of dried beans it buys. Each row of its NumPy array is one batch: moisture in percent, beans per 100 g, days of fermentation, and a quality score from 0 to 10. The buyer from the export company asks three questions: "What does moisture look like across all batches?", "How good are the batches that were fermented the shortest?" and "What do the best and the worst batches have in common?"

**Task.** In `solution.py` write three functions. Use NumPy reductions and masks, not loops over rows.

1. `five_numbers(values) -> dict` returns `{"min", "p25", "median", "p75", "max"}` as Python floats for a 1-D array. `NaN` values are left out (`np.nanpercentile`, `np.nanmin`, ...). Use NumPy's default percentile method. An array with no real value raises `ValueError`.
2. `mean_of_lowest(data, key_col, target_col, fraction=0.2) -> float`. Leave out rows whose key is `NaN`. Sort the remaining rows by the key column (smallest first, a stable sort), keep the first `k = max(1, int(fraction * m))` of them, where `m` is the number of rows left, and return the mean of their `target_col`. `fraction` must be in `(0, 1]`, otherwise `ValueError`.
3. `best_and_worst_profiles(data, quality_col) -> tuple[np.ndarray, np.ndarray]` returns two 1-D arrays: the mean of **every** column over the rows with the highest quality, and the same over the rows with the lowest quality. Several rows can share the top or bottom score; all of them count.

**Why this is a piece of the project.** The sales cleaner's report describes what it found, not only what it changed: the spread of prices, and the totals of the groups that matter. These are the same three reductions.

**What if** you used `np.percentile` on data with a `NaN` in it? The answer is `nan`, for every percentile. It is loud, so you notice, but the report would be empty. Decide on purpose that missing values are left out, and say so.

**What if** two batches have exactly the same fermentation time, on the edge of the lowest 20 %? A stable sort keeps their original order, so your answer is the same every time you run it. An unstable one could pick a different batch from run to run.

*Adapted from the 01 Edu subject [NumPy, exercise 8](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/numpy), rewritten for this course.*
