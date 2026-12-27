# E03. Quantization: smaller numbers, small errors

**Scenario.** A 70-billion-parameter model in 16-bit needs about 141 GB for its weights. Stored as 8-bit integers it needs about half, and as 4-bit about a quarter, so it fits on fewer GPUs and every decode step reads less memory, which makes it faster. The price is rounding error. You implement the simplest form, symmetric quantization with a scale per group of weights, and measure the error yourself.

Only the Python standard library is needed.

**Task.** In `solution.py`. Weights are plain lists of floats.

- `quantize(values, bits)`: symmetric quantization of the whole list with one scale. The largest integer is `qmax = 2 ** (bits - 1) - 1` (127 for 8 bits, 7 for 4 bits). `scale = max(abs(v)) / qmax`, or `1.0` if all values are 0. Each value becomes `round(v / scale)`, clamped to `[-qmax, qmax]`. Return `(ints, scale)`.
- `dequantize(ints, scale)`: `[q * scale for q in ints]`.
- `quantize_groups(values, bits, group_size)`: split the list into consecutive groups of `group_size` (the last may be shorter), quantize each with its own scale, and return the dequantized values for the whole list.
- `max_error(a, b)`: the largest absolute difference between two lists, rounded to 6 places.

**What if** one weight in a row is an outlier, 50 times larger than the rest? With one scale for the whole row, the scale is set by the outlier, and every other weight is rounded to a handful of levels, often to zero. Smaller groups give each group its own scale, which is why practical 4-bit formats use groups of 32 to 128 weights, and why methods such as GPTQ and AWQ work hard on outliers.
