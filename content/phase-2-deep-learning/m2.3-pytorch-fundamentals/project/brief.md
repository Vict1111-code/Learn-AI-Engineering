# Project: Your Training Template

## The real problem
Every new project in your team begins with somebody copying a training script from an old one, together with its old bugs. You are asked to build the script everyone copies from now on. It must be short enough to read in ten minutes, safe against the classic mistakes, and able to survive a power cut. You will use it yourself in Modules 2.4 to 2.7 and in Project 2.

## What you build
A **public** repository `torch-training-template`, or a folder `m2.3-training-template/` in your solutions repo. A repository of its own is better: you will show this one to employers.

### Part A: the template
1. `config.py`: a dataclass with every setting: data name, layer sizes, learning rate, warmup, epochs, batch size, clipping, patience, seed, device. It can be saved to JSON and loaded again. No setting is hidden anywhere else.
2. `data_module.py`: your own `Dataset`, statistics learned from the training part only, and loaders with a repeatable order. A `describe_batch` function prints shapes, types, ranges and labels.
3. `model.py`: an MLP built with `nn.Module`, with the input mean and standard deviation stored as **buffers**, so that a saved model accepts raw data.
4. `engine.py`: training and evaluation from E03, with warmup and cosine from Module 2.2, clipping, the gradient norm in the log, the best weights and early stopping.
5. `checkpoint.py`: last and best checkpoint, safe saving, and exact continuation from E04.
6. `train.py`: `python train.py --data digits --lr 0.003` and `python train.py --resume runs/<name>/last.pt`. Each run gets its own folder with configuration, log (JSON lines) and checkpoints.
7. `predict.py`: loads **only** a checkpoint file and a CSV with raw rows, and writes predictions. It must not import anything from the training data.

### Part B: use it twice
Download `data.py` below. Train on both datasets **without changing any code**, only the configuration. Use the test part once, at the end, with 5 seeds.

| Test accuracy | Always the biggest class | Logistic regression | My small network (5 seeds) |
|---|---|---|---|
| `digits` (10 classes) | 0.13 | 0.975 | 0.976 |
| `cancer` (2 classes) | 0.59 | 0.974 | 0.970 |

Your means should reach at least **0.96** on `digits` and **0.95** on `cancer`. Note what the table says: on small data like this, a network is *not* better than logistic regression. Your README must say so honestly and explain when you would use the template instead.

### Part C: try to break it
Show each of these with a test or a short log:
1. **The power cut.** Kill the training with Ctrl+C or `kill` in the middle of a run, resume it, and show that the final weights are identical to a run that was never stopped. Exact equality is required on the CPU.
2. **One batch.** The model can memorize a single batch.
3. **A bad batch.** One batch with values 1,000 times too large does not destroy the run.
4. **A wrong file.** Loading a checkpoint into a model of another size gives an error that a person can understand.
5. **Speed.** Time one epoch in total and the loader alone. Is the data or the model the bottleneck?

### The write-up
`README.md`: a quick start with at most five commands, a picture or table of the files, the results table, "How to use this for a new dataset" in at most ten steps, and what the template does *not* do.

### Tests
At least 12 meaningful pytest tests that run in under one minute, including: exact resume; best weights are kept, not the last; evaluation changes nothing; the validation data does not influence the statistics; the parameter count matches the number on paper; `predict.py` gives the same result as the model in memory; configuration to JSON and back; and the same seed gives the same history.

## Out of scope
PyTorch Lightning or another training framework, more than one GPU, mixed precision (Module 2.7), and images as files (Module 2.4).

## Hints
- Resuming in the middle of an *epoch* is hard. Save at the end of each epoch and say so in the README.
- For exact resume, the shuffle order must also continue. The loader's own generator has a state that you can save, or you can make the order depend on the seed and the epoch number.
- Write `predict.py` early. It shows what you forgot to save.
- The best test of your quick start is a new, empty folder.
- The whole training code should fit in about 300 lines. If it is much longer, something is doing a job nobody asked for.
