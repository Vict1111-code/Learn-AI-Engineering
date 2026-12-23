# E02. The curve doctor
**Scenario.** Your team starts 40 training runs every night. In the morning somebody scrolls through 40 pictures. You write a small doctor that reads the curves and names the *first* problem of every run, so that people look only at the sick ones.

**Task.** `train` and `val` are lists with the loss after each epoch, both of the same length, at least 5. `classes` is the number of classes, so guessing costs `log(classes)`.

`diagnose(train, val, classes)` returns the **first** word that fits, in this order:

1. `"nan"`: any number in either list is not finite.
2. `"exploding"`: the last training loss is more than 3 times the first one.
3. `"flat"`: the last training loss is still above 95% of `log(classes)`.
4. `"unstable"`: the training loss rose by more than 20% of the previous value in more than a quarter of the steps between epochs.
5. `"overfitting"`: the last validation loss is more than 10% above the *best* validation loss, and the training loss at the end is lower than it was at the best validation epoch.
6. `"suspicious"`: the last validation loss is less than half of the last training loss.
7. `"not finished"`: both losses still fell by more than 2% in the last epoch.
8. `"healthy"`.

Also write:

- `best_epoch(val)`: the number of the epoch with the lowest validation loss, counted from 0. The first one if there are several. Ignore `nan`. Raise `ValueError` if every value is `nan`.
- `dead_share(H)`: `H` has shape `(examples, neurons)` and holds the output of a ReLU layer. The share of neurons that are 0 for **every** example.
- `update_ratio(before, after)`: the length of the change divided by the length of `before`, for one weight array. Around 0.001 per step is a common healthy value.

**What if** you looked for overfitting before looking for `nan`? A comparison with `nan` is always false, so the doctor would say "healthy" about a dead run. The order is part of the diagnosis.
