# E05. A stratified golden set: every slice gets its seats

**Scenario.** Kora Home has 1,000 logged support questions from last month: 600 about delivery, 300 about refunds, 80 about accounts and 20 written in Pidgin. You can afford to label 100. A random draw of 100 would bring about two Pidgin questions, too few to say anything about that slice. So you draw a **stratified** sample: every slice first gets a minimum number of seats, and the rest are shared in proportion to the size of each slice.

Only the Python standard library is needed (`random`).

**Task.** In `solution.py`. A case is a dict with an `"id"` and tag keys such as `"topic"`.

- `slice_counts(cases, key)`: a dict from each value of `case.get(key)` to the number of cases with it (a missing key counts under `None`).
- `allocate(counts, total, minimum=1)`: `counts` maps a slice to the number of cases in its pool. Return a dict with the number to draw from every slice, summing to `total`:
  1. Raise `ValueError` if `total` is below 0 or above the sum of `counts`.
  2. Each slice first gets `min(minimum, its count)`. Raise `ValueError` if these already add up to more than `total`.
  3. Share what is left (`rest`) in proportion to each slice's remaining room (its count minus what it already got): slice `s` gets `int(rest * room_s / total_room)`.
  4. Give the seats still missing one each to the slices with the largest fractional part of `rest * room_s / total_room`, ties by slice name (as text).
- `stratified_sample(cases, key, total, minimum=1, seed=0)`: group the cases by `case.get(key)`, compute the quotas with `allocate`, then with one `rng = random.Random(seed)` go through the slices sorted by name (as text) and draw each quota with `rng.sample(positions_of_that_slice, quota)`. Return the chosen cases in their **original** order.

**Why this is a piece of the project.** The project turns a month of traces into a golden dataset. Stratified sampling is how you pick which traces get labelled, so the small slices you must report on are big enough to report.

**What if** you report the overall pass rate of a stratified sample? With a minimum of 10, Pidgin gets 11 seats in 100 but only 2 percent of real traffic, so it counts five times too much. Report per slice, or weight each slice by its real share when you need one overall number.

**What if** a slice has fewer cases than the minimum? It gets all of them, and the report should say that the slice is small, as E01 does.
