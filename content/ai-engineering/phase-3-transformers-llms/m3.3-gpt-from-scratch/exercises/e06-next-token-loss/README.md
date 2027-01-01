# E06. From log loss to next-token loss
**Scenario.** A loan team in Lagos already uses the *log loss* to judge a model that says yes or no: "will this customer repay?". Your GPT makes the same kind of guess, only with 4,096 possible answers instead of two. You show the team that it is the same measure, and add the two checks that every GPT training starts with.

Only NumPy is needed. Probabilities are given directly, not scores.

**Task.**

- `log_loss(y_true, y_pred, eps=1e-15)`: the binary log loss, `-mean(y log p + (1 - y) log(1 - p))`, where `p` is clipped to `[eps, 1 - eps]` so that a certain wrong answer gives a large number instead of infinity.
- `next_token_loss(probs, targets, ignore=-1, eps=1e-15)`: `probs` is `(n, vocab)`, each row adds up to 1, and `targets` holds one token number per row. The mean of `-log probs[i, targets[i]]` over the rows whose target is not `ignore`, with the same clipping. Raise `ValueError` if no row is counted.
- `perplexity(loss)`: `e` to the power of the loss.
- `uniform_loss(vocab)`: the loss of a model that gives every token the same chance.
- `first_loss_ok(loss, vocab, tolerance=0.05)`: `True` if the loss of an untrained model is within `tolerance` (a share, so 5%) of `uniform_loss(vocab)`. Far above means "sure and wrong"; far below means that the answers leak into the input.

**Why this is a piece of the project.** The first line of your training log is the first loss, and your report compares it with `log(vocab)`. This is the check.

**What if** you compare the two measures directly? A yes/no model that says "repays" with probability `p` is a next-token model with a vocabulary of two, and the rows `[1 - p, p]`. The two losses are the same number. One test checks it.

*Adapted from the 01 Edu subject [Neural Networks, exercise 3](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/neural-networks), rewritten for this course.*
