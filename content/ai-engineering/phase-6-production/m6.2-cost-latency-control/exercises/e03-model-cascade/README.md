# E03. A model cascade: cheap first, expensive when unsure

**Scenario.** A small model answers most support questions correctly at a tenth of the price. For the rest you want the large model. A **cascade** asks the small model first and sends the question on to the large model when the small one is not confident enough. Where you set that confidence threshold decides both the bill and the quality, so you measure it on a labelled set instead of guessing.

Only the Python standard library is needed.

**Task.** In `solution.py`. Each case is `{"id", "small_correct", "small_confidence", "large_correct"}`, from running both models on a labelled evaluation set.

- `run_cascade(cases, threshold, small_cost, large_cost)`: every case costs `small_cost`; a case whose `small_confidence` is below `threshold` is escalated and also costs `large_cost`, and its correctness is `large_correct`; otherwise it is `small_correct`. Return `{"accuracy", "cost", "escalated"}`: accuracy as a fraction rounded to 3 places, total cost rounded to 6, and the number of escalated cases.
- `large_only(cases, large_cost)`: the same dict for sending everything to the large model (`escalated` is the number of cases).
- `best_threshold(cases, thresholds, small_cost, large_cost, min_accuracy)`: of the given thresholds, the one with the lowest cost whose accuracy is at least `min_accuracy`; on a tie in cost, the lower threshold. `None` if none qualifies.

**What if** the small model's confidence does not track its correctness at all? Then the threshold only decides how many questions you escalate, not which ones, and the cascade cannot beat "send a random share to the large model". Check that confidence separates right from wrong before you build on it.
