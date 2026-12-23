# E02. Turn several opinions into one label
**Scenario.** Each photo of a crop leaf is labelled by three to five people. Some are careful, one clicks at random. A plain majority vote treats them the same. You hid a few photos with known answers (**gold questions**) in the work, so you can measure how reliable each person is.

**Task.** `votes` is a list of `(item, worker, label)`. Implement:

- `worker_accuracy(votes, gold, smoothing=1.0)`: `gold` maps some items to their true label. Return `{worker: (correct + smoothing) / (answered + 2 * smoothing)}` counted on gold items only. Workers who saw no gold item get `0.5`. Include every worker that appears in `votes`.
- `majority_vote(votes)`: `{item: label}`, or `None` for an item with a tie for first place.
- `weighted_vote(votes, accuracy, min_margin=0.0)`: each vote counts `max(accuracy - 0.5, 0)`. The label with the largest total wins. Return `{item: label}`, with `None` when the best total is 0, or when the gap between the best and the second-best total (0 if there is only one label) is not greater than `min_margin`.

`None` means "send this one to an expert", and that is a perfectly good answer.

**What if** you forced a label on every tie? Those are exactly the hard cases, so you would add your noisiest labels where the model most needs good ones.
