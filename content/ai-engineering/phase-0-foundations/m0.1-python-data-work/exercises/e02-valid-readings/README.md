# E02. Trust the readings, count the rejects

**Scenario.** A delivery company logs parcel weights in kg. A faulty scale sometimes writes `0`, a negative number, or leaves `nan`.

**Task.** Implement `summarize_weights(weights)` returning a dict:

```python
{"valid": int, "rejected": int, "mean": float}
```

- A reading is valid when it is not `nan` and is strictly greater than 0.
- `mean` is the mean of valid readings. If there are no valid readings, `mean` is `float("nan")`.
- Use a boolean mask. No loops.

**What if** 30% of readings are rejected tomorrow? The `rejected` count is what tells the business the scale needs repair, which is why we report it instead of hiding it.
