# E04. The whole block
**Scenario.** A model with 80 layers is 80 times the same block. Whoever understands one, can read the code of every open model. You build it in the form that most of them use today: normalization *before* each part, and a feed-forward part with a gate.

This exercise needs PyTorch and runs on your own computer. `CausalAttention` is given, since you wrote it in E02.

**Task.**

- `class RMSNorm(nn.Module)` with `__init__(self, d, eps=1e-6)`: one parameter `weight` of `d` ones. Divide every token by its root mean square, `sqrt(mean(x²) + eps)` over the last axis, and multiply by `weight`.
- `hidden_size(d, multiple=8)`: two thirds of `4 * d`, rounded **up** to the next multiple of `multiple`. For `d = 64` it is 176.
- `class FeedForward(nn.Module)` with `__init__(self, d, hidden)`: three linear layers without bias, `gate` and `up` from `d` to `hidden`, and `down` from `hidden` to `d`. The output is `down(silu(gate(x)) * up(x))`.
- `class Block(nn.Module)` with `__init__(self, d, heads)`, and the parts `norm1`, `attention`, `norm2`, `feed_forward` (with `hidden_size(d)`):
  - `x = x + attention(norm1(x))`
  - `x = x + feed_forward(norm2(x))`
- `parameters_of_block(d)`: the number of parameters **by calculation**, without building a block.
- `trace(block, x)`: runs the block and returns a list of `(name, shape)`, in the order of the calculation, for exactly these names: `"input"`, `"norm1"`, `"attention"`, `"after attention"`, `"norm2"`, `"gate"`, `"up"`, `"down"`, `"output"`. Shapes are tuples.

**What if** you forget the `x +`? The block still runs. But the signal of the first layers has to survive every later layer, and so does the gradient on its way back. In lesson 4 you see what this does to a deep stack.

**Hint.** For `trace`, simply do the steps of `forward` one by one and write down each shape.
