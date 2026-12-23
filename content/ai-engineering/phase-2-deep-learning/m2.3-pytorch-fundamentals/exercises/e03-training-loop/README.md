# E03. The training loop, from a blank file
**Scenario.** In an interview you are asked to write a PyTorch training loop on an empty page. At work you will write or repair one every month. Do this exercise with everything closed. When it passes, delete it and write it again tomorrow.

**Task.** The loaders give `(x, y)` pairs, and `loss_fn(model(x), y)` returns the mean loss of the batch.

- `train_one_epoch(model, loader, loss_fn, optimizer, clip=None)`: put the model in training mode and make one step per batch. If `clip` is given, clip the total gradient norm to it. Return the mean loss **per example** as a float: batches of different sizes must count by their size.
- `evaluate(model, loader, loss_fn)`: return `(mean loss per example, accuracy)`. Use evaluation mode, record no graph, and change nothing. When it finishes, the model must be back in the mode it was in before.
- `fit(model, train_loader, val_loader, loss_fn, optimizer, epochs, patience=None)`: train and evaluate after each epoch. Return a list with one dict per epoch: `{"epoch": 1, "train_loss": ..., "val_loss": ..., "val_acc": ...}`. At the end the model must hold the weights of the epoch with the **lowest validation loss**. If `patience` is given, stop after that many epochs in a row without a new best.

**What if** you kept the best weights with `best = model.state_dict()`? That dictionary points at the live weights. They keep changing while you train, so your "best" would always be the last. You need a copy.
