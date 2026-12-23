# Project: Train a Network on Your Own Engine

## The real problem
A colleague says: "I use PyTorch every day, but if the loss does something strange, I just change numbers until it stops." You want to be the person who knows. So you will train a real, if tiny, neural network with nothing but your own code, prove that its gradients are right, break it on purpose, and explain each failure.

## What you build
A folder `m2.1-my-engine/` in **your solutions repo**.

### Data
Download `make_data.py` below. It creates two interleaved half circles: 200 training points and 1,000 test points. The data is synthetic. Do not edit it.

### Part A: the library
1. `engine.py`: your `Value` class from Exercise E04, with a docstring in your own words that explains `backward()`.
2. `nn.py`: `Neuron`, `Layer` and `MLP` built only on `Value`, with `parameters()` and `zero_grad()`. The hidden activation can be chosen. The weights start random with a sensible scale, and with a seed.
3. A binary cross-entropy that takes logits and does not break for a logit of 1000.
4. **No NumPy, PyTorch or other library in these files.** Only Python.

### Part B: train
1. `train.py`: mini-batches of 32, plain gradient descent, fixed seed. It logs loss and accuracy with your Module 1.6 tracker.
2. A baseline first: the same training with **no hidden layer**. It should reach about 0.885 on the test points.
3. Your network must reach a **test accuracy of at least 0.95 for three different seeds**. For comparison, my run with layers `[2, 8, 8, 1]`, tanh, 300 steps and a learning rate of 0.5 gave 0.974 or 0.975 with each of three seeds, in 6 to 10 seconds.
4. Choose layers and learning rate on part of the *training* points. Use the test points once, at the end.
5. `boundary.png`: a plot of the decision boundary with the training points. Matplotlib is allowed here.

### Part C: prove it
1. `check_gradients.py`: compare your engine with central differences for every parameter of a small network, **and** with PyTorch on the same network, weights and batch. Print the largest relative error of each. PyTorch is used only here.
2. The memorize test: a network must reach a loss below 0.05 on eight points.
3. The first loss, before training, compared with `log(2)`, and an explanation if it is far away.

### Part D: break it on purpose
Make each change alone, record the loss curve, and write two or three sentences about *why* it looks like that:
1. All weights start at zero.
2. The gradients are never zeroed.
3. The hidden activation is removed.
4. `+=` becomes `=` in `__mul__`.
5. A learning rate 100 times too large.

One of them may surprise you. Report what you saw, not what you expected.

### The write-up
`README.md`: how to run everything, a results table with the three seeds, the boundary plot, the five experiments, and a short section called "What PyTorch does that mine does not". Measure how long one training step takes for your engine and for PyTorch.

### Tests
At least 10 meaningful pytest tests, including: gradients agree with central differences; a value used twice; plain numbers on either side; two `backward()` calls add up; `zero_grad` works; the number of parameters is right; the loss survives a logit of 1000; and the same seed gives the same final loss.

## Out of scope
Arrays inside the engine, GPUs, momentum or Adam (Module 2.2), and image data.

## Hints
- Start with one neuron and one point. Do the numbers on paper, then compare.
- `sum(...)` in Python starts from the number 0, so `0 + Value` must work.
- If training is slow, use fewer neurons first. A scalar engine creates thousands of objects per step.
- The micrograd repository solves a similar problem. Read it *after* your engine passes its tests, and note one thing it does better.
