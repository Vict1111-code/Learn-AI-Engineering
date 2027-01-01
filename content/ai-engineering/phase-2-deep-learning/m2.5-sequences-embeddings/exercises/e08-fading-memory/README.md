# E08. How fast does the memory fade?

**Scenario.** Your colleague's RNN must connect "The **cows** …" with "… **are** ill" 30 words later, and it never learns to. She says "train longer". Before she burns another night of GPU time, you measure the problem itself: how much of the learning signal from the last word still reaches the first one. Then you compare it with the memory of an LSTM cell.

**Task.** Rows are vectors, as in E07: `h_t = tanh(x_t @ Wx + h_{t-1} @ Wh + b)`.

- `backprop_norms(Wh, H, g)`: `H` is the `(T, hidden)` array of hidden states of one sequence, and `g` is the gradient of the loss with respect to the **last** state. Walk backwards with the chain rule: the gradient with respect to `h_{t-1}` is `(grad_t * (1 - H[t] ** 2)) @ Wh.T`. Return a list of `T` floats: the length (norm) of the gradient with respect to `h_{T-1}`, `h_{T-2}`, …, `h_0`, in this order. So the first entry is the norm of `g`.
- `steps_until_faded(norms, fraction=0.01)`: the first index `k` with `norms[k] < fraction * norms[0]`, or `None` if that never happens.
- `cell_memory(forget, steps)`: an LSTM keeps `forget` of its cell memory at each step (a number between 0 and 1, the same at every step here). Return the share that is left after `steps` steps.
- `forget_gate(bias)`: the forget value of a cell whose gate sees only its bias: `sigmoid(bias) = 1 / (1 + exp(-bias))`.

**What if** `Wh` is small? Each step multiplies the gradient by something smaller than one, and after 20 steps almost nothing arrives. The early words get no signal, so the model cannot learn to use them, however long it trains. Train longer does not help; a different architecture does.

**What if** `Wh` is large? The product grows instead, and the updates explode. Clipping (Module 2.2) stops the explosion. Nothing simple stops the fading. That asymmetry is why plain RNNs were given up for long texts.

**What if** you set the forget bias of an LSTM to 3 instead of 1? Then `forget_gate` gives about 0.95 instead of 0.73, and after 40 steps about 14 % of the memory is left instead of almost nothing. This is the fix of example 5, in one line of arithmetic.

**Why this is a piece of the project.** In lesson 4 you claim that plain RNNs forget. These four functions turn the claim into numbers that you can print next to your experiment.
