# E01. A convolution, by hand
**Scenario.** A small camera on a farm gate must run a tiny network on a chip that has no PyTorch. You have the weights. You need the two operations that make up almost the whole network, and you need them to agree with PyTorch exactly.

**Task.** One image `x` has shape `(C, H, W)`.

- `output_size(size, kernel, stride=1, padding=0)`: `(size + 2*padding - kernel) // stride + 1`. Raise `ValueError` if the kernel does not fit.
- `conv2d(x, W, b, stride=1, padding=0)`: `W` has shape `(K, C, h, w)`, `b` has shape `(K,)`. Return `(K, H_out, W_out)`. At each position, multiply the patch of the image by the filter, add everything up over all channels, and add the bias. Padding means zeros around the image. Like PyTorch, do **not** flip the filter.
- `max_pool2d(x, size)`: the maximum of each `size` by `size` square, with the stride equal to `size`. Rows and columns that do not fill a whole square are dropped.
- `receptive_field(layers)`: `layers` is a list of `(kernel, stride)` pairs from the input to the output. Return how many input pixels, in one direction, one output value can see. Start with `field = 1` and `jump = 1`. For each layer: `field += (kernel - 1) * jump`, then `jump *= stride`.

Loops over the output positions are fine. Do not loop over the channels or over the pixels in a patch.

**What if** the receptive field is 7 pixels and a pump in your photo is 60 pixels wide? No single output can see the whole pump. The network can recognize a bolt, never a pump. Stride and pooling make the field grow quickly.
