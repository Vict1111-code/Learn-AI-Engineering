# E03. How worried should a positive test make you?
**Scenario.** A fraud filter flags 1% of transactions as suspicious by chance when they are fine (false positive rate), catches 90% of real fraud (sensitivity), and real fraud is 0.5% of all transactions. A transaction is flagged. What is the chance it is truly fraud?

**Task.** Implement `posterior(prior, sensitivity, false_positive_rate)` returning P(fraud | flagged) with Bayes' theorem. Then `update_many(prior, results, sensitivity, false_positive_rate)` where `results` is a list of booleans (flag or not flag) from independent checks; apply the update after each check and return the final probability.

Validate that probabilities are in `[0, 1]`; raise `ValueError` otherwise.

**What if** you ignored the prior? You would say 90%. The real answer is far lower, which is why banks do not freeze every flagged account on the spot.
