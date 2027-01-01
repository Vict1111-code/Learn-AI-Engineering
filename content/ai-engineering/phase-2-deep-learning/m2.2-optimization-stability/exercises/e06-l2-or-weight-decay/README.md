# E06. L2 in Adam is not weight decay
**Scenario.** Two teams at a fintech in Nairobi train the same fraud model with Adam and "a weight decay of 0.1". One team adds `0.1 * w` to the gradient (the L2 way). The other uses AdamW, which shrinks the weights directly. Their models end up very different, and each team thinks the other has a bug. Nobody does: the two methods only agree for plain SGD. You will show the difference on the simplest case there is: weights whose loss gradient is zero, so that only the decay moves them.

**Task.** `w` is a 1-D array. `grad_fn(w)` returns the loss gradient. Use `betas=(0.9, 0.999)` and `eps=1e-8`, with the bias correction of lesson 2 (the step counter starts at 1). Do not change the `w` you are given.

- `adam_l2(w, grad_fn, lr, wd, steps)`: at every step use `g = grad_fn(w) + wd * w` in an ordinary Adam update. Return the final `w`.
- `adamw(w, grad_fn, lr, wd, steps)`: at every step first shrink, `w = w - lr * wd * w`, then do an Adam update with `g = grad_fn(w)`, where `w` is the shrunk value. When `g` is zero everywhere, the Adam part moves nothing. Return the final `w`.
- `decay_factor(lr, wd, steps)`: what AdamW does to a weight with zero loss gradient after `steps` steps: `(1 - lr * wd) ** steps`.

**Why this is a piece of the project.** In the project, Adam and AdamW are separate entries. If you cannot say how they differ, you cannot explain a difference in the results. After this exercise you can: AdamW shrinks every weight by the same *fraction*; Adam with L2 moves every weight by about the same *amount*, whatever its size.

**What if** one weight is 100 and another is 0.01, both with zero loss gradient? AdamW shrinks both by the same fraction, `lr * wd`, at every step. Adam with L2 divides the decay by its own running size, so both move by about `lr` per step: the small weight crosses zero almost at once, and the large one hardly notices. That is the point of the AdamW paper.
