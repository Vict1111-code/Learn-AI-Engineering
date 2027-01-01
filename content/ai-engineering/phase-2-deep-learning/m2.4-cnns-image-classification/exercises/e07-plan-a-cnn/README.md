# E07. Plan the network on paper first
**Scenario.** A drone company in Kigali wants a small CNN that runs on the drone itself, with a budget of 50,000 weights and a fixed amount of memory for the feature maps. Before anyone trains anything, the team lead asks for a table: for each layer, the shape of its output, its number of weights, and how many input pixels one of its values can see. You write the function that produces that table, so that every design can be checked in a second.

**Task.** The input is `(channels, height, width)`. A plan is a list of dicts:

- `{"type": "conv", "out": C, "k": k, "s": s, "p": p}`: a `k` by `k` convolution with `C` filters, stride `s` and padding `p`, with a bias. Its weights: `k * k * C_in * C + C`.
- `{"type": "pool", "k": k}`: max pooling with a `k` by `k` window and stride `k`, no weights. Channels stay the same.
- `{"type": "gap"}`: global average pooling: output `(C, 1, 1)`, no weights. It sees the whole image.
- `{"type": "linear", "out": n}`: a fully connected layer on the flattened input, with a bias: `C * H * W * n + n` weights, output `(n, 1, 1)`.

Write `plan_table(input_shape, plan)`, returning one dict per layer: `{"type": ..., "shape": (C, H, W), "params": ..., "field": ...}`.

- Sizes: a conv gives `(H + 2p - k) // s + 1`; a pool gives `H // k` (and the same for `W`).
- Receptive field, as in exercise E01: start with `field = 1`, `jump = 1`. A conv or a pool adds `(k - 1) * jump` to `field`, then multiplies `jump` by its stride (a pool's stride is `k`). After `gap` or `linear`, `field` is `None`, because every output depends on the whole image.
- Raise `ValueError` if a size would fall below 1, or for an unknown type.

And `totals(table)`: `(total_params, largest_map)`, where `largest_map` is the largest number of values `C * H * W` in any one output.

**Why this is a piece of the project.** Your project report must say why your network is the size it is. This table is that argument: weights within budget, a receptive field large enough to see a whole shoe, and no feature map too large for the memory.

**What if** you flatten a `64 x 7 x 7` map into a linear layer with 10 outputs? That single layer has 31,370 weights, more than all the convolutions before it in a small network. A global average first brings it to 650. This is why most modern CNNs end with `gap`.
