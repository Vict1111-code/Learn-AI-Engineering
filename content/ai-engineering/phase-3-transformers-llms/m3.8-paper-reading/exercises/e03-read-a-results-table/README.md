# E03. Read a results table like a reviewer

**Scenario.** The chain-of-thought paper (Wei and others, 2022) says that asking a model to write out its reasoning helps on math word problems, but only for large models. Its appendix table 2 gives the accuracy on GSM8K for each model size, with standard prompting and with chain of thought. You turn that claim into numbers you can check, and decide which differences are larger than the noise of a test set with 1,319 problems.

Only the Python standard library is needed. A row is `(family, size, standard, cot)`, with accuracies in percent, in the order of the table (small to large within a family).

**Task.**

- `gains(rows)`: a list of `(family, size, cot - standard)`, rounded to one decimal.
- `first_size_that_helps(rows, family, margin=0.0)`: the size (as written, for example `"68B"`) of the smallest model of that family whose gain is larger than `margin`. `None` if there is none.
- `standard_error(accuracy, n)`: the standard error of an accuracy measured on `n` problems, in percentage points: `100 · sqrt(p · (1 − p) / n)` with `p = accuracy / 100`.
- `difference_is_clear(a, b, n=1319)`: true if `|a − b|` is more than twice `sqrt(se_a² + se_b²)`. This treats the two runs as independent. Both runs use the same problems, so a paired test (as in M3.7) would be sharper, but the paper does not give the answers per problem.
- `absolute_and_relative(standard, cot)`: `(cot − standard, cot / standard)`, both rounded to two decimals.

**What if** you report only the relative gain? For PaLM 540B the accuracy goes from 17.9% to 56.9%: 3.18 times better, or 39 points. For LaMDA 420M it goes from 2.6% to 0.4%. A report that says "chain of thought makes small models six times worse" is true and misleading: two points on a test where both are near zero. Give both numbers, and the noise.
