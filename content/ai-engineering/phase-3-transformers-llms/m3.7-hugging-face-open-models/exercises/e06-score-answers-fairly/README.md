# E06. Score the answers fairly

**Scenario.** Your two open models answered the same questions about Nigerian geography. Model A wrote "Abuja." and model B wrote "The capital is Abuja". The answer key says "Abuja". A plain string comparison gives both 0, and a lazy "contains" gives both 1, including a model that wrote "Lagos, not Abuja". Reading-comprehension benchmarks solved this long ago: **normalise** both texts the same way first (lowercase, no punctuation, no articles, single spaces), then compare exactly, and also give partial credit by the words that overlap. You write that scorer, so that both models are judged by the same ruler.

Only the Python standard library is needed.

**Task.**

- `normalize(text)`: lowercase; remove every character in `string.punctuation`; remove the words `a`, `an` and `the`; and join the remaining words with single spaces (no spaces at the ends).
- `exact_match(prediction, truths)`: `truths` is a list of accepted answers. `1.0` if the normalised prediction equals any normalised truth, otherwise `0.0`.
- `token_f1(prediction, truth)`: split both normalised texts into words. The overlap is the number of words they share, counted with repeats (`collections.Counter` and `&`). Precision is overlap divided by the prediction's words, recall is overlap divided by the truth's words, and F1 their harmonic mean. If both are empty, `1.0`; if only one is, or the overlap is 0, `0.0`.
- `score(predictions, truths)`: `predictions` is a list of strings and `truths` a list of lists, one per question. Returns `{"exact_match": ..., "f1": ...}`, the means over the questions, with each question's F1 the **best** over its accepted answers. Raise `ValueError` if the lists are empty or of different lengths.

**Why this is a piece of the project.** The project compares two models on ten questions. Use this scorer for both, and write in the report exactly which normalisation you used: it is part of the result.

**What if** one model writes long, friendly sentences and the other only the answer? Exact match punishes the friendly one, F1 punishes it less. Report both numbers, and read the answers: a scorer can only be fair in the ways you told it to be.

*Adapted from the 01 Edu subject [natural-language-processing, exercise 6](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/natural-language-processing), rewritten for this course.*
