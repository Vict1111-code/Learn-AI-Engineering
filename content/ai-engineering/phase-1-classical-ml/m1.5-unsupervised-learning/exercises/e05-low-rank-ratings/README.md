# E05. Recommend films with a low-rank guess

**Scenario.** A small Nollywood streaming app in Enugu has ratings from 1 to 5, but each viewer has rated only a few films. The product team wants a "You may also like" row. The idea behind many recommenders is simple: people's tastes are built from a **few hidden tastes** (comedy or drama, old or new), so the full table of ratings should be close to a table of low rank. Fill the gaps with a first guess, keep only the strongest directions of the SVD, and read the improved guesses off the result.

**Task.** `R` is a `(users, films)` float array with `nan` where a user has not rated a film. NumPy and stdlib only.

- `fill_with_user_means(R)`: return `(filled, means)`. `means[u]` is the mean of user `u`'s ratings; a user with no ratings gets the mean of **all** known ratings. `filled` is `R` with every `nan` replaced by that user's mean. Raise `ValueError` if `R` has no ratings at all. Do not change `R`.
- `low_rank(R, rank)`: fill, subtract each user's mean from their row, take the SVD, keep the first `rank` singular values, rebuild, and add the means back. Return the `(users, films)` predictions. With `rank <= 0` the prediction is simply each user's mean.
- `rmse_on(triples, P)`: `triples` is a list of `(user, film, true_rating)`. Return the root mean squared error of `P[user, film]`. Raise `ValueError` for an empty list.
- `recommend(R, P, user, n)`: the `n` films that `user` has **not** rated, highest prediction first; ties go to the lower film number. Return a list of ints (shorter than `n` if there are not enough films).

**Why this is a piece of the project.** It is the same tool as PCA: keep a few strong directions and throw the rest away. In the segments audit you reconstruct customers from a few components; here you reconstruct missing ratings. Seeing the error rise when you keep *too many* components is the best argument for choosing the number with held-out data.

**What if** you keep every component? The rebuilt table equals the filled table exactly, so the prediction for every gap is just your first guess, the user's mean. More components are not always better: they bring back the noise you wanted to remove. The tests check that two components beat five.

**What if** you recommend films the viewer has already rated? The row fills with films they know, and the feature looks broken. Always remove what was seen.

*Adapted from the 01 Edu subject [Matrix Factorization Recommender System, SVD model](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/00-Piscines/piscine-ai/quest-03-models-and-evaluation-pipelines/matrix-factorization), rewritten for this course.*
