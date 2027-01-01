# E05. Int8 weights in numpy, row by row

**Scenario.** Exercise 3 quantized a list of floats by hand. Real weights live in big numpy arrays, and the question Kora's CTO asks is concrete: "If we store this layer in 8 bits, how many bytes do we save, and how wrong do its outputs get?" You quantize a weight matrix to `int8` with **one scale per row** (each row is one output of the layer), measure the memory with `nbytes`, and measure the error on what the layer actually computes, `w @ x`, rather than on the weights alone.

You need `numpy`.

**Task.** In `solution.py`. `w` is a 2-D array (rows × columns).

- `quantize_rows(w)`: convert `w` to `float32`. For each row, `scale = max(|row|) / 127`, or `1.0` for a row of zeros. Each weight becomes `np.round(w / scale)` (numpy rounds halves to the even number: 63.5 becomes 64, 62.5 becomes 62), clipped to `[-127, 127]` and stored as `np.int8`. Return `(q, scales)`, with `scales` a `float32` array with one value per row.
- `dequantize_rows(q, scales)`: `q * scale` for each row, as a `float32` array of the same shape.
- `memory_report(w)`: a dict of Python ints, the bytes needed to store `w` as `"float32"`, as `"float16"`, and as `"int8"`, where the int8 size **includes the scales**. Use `.nbytes`.
- `output_error(w, x)`: the relative error of the layer's output, `‖w @ x − ŵ @ x‖ / ‖w @ x‖`, where `ŵ` is the dequantized `w`, as a Python float rounded to 6 places (`0.0` if `w @ x` is all zeros).

**Why this is a piece of the project.** The project's planner decides the precision of Kora's model. The memory column of your plan is this report, multiplied across every layer; the quality column needs the eval set of lesson 4, but this error tells you quickly whether a format is even worth evaluating.

**What if** you used one scale for the whole matrix, as the starter does? One large weight anywhere sets the scale for everything, and in every other row most weights round to 0. Per-row (or per-group) scales cost a few extra bytes, 256 bytes here against 16,384 for the weights, and keep each row's detail.

**What if** you skipped `np.clip`? A value exactly at the edge is safe, but with a shared or rounded scale a weight can come out as 128, which does not fit in `int8`. The conversion does not raise an error: it gives a wrong number, often −128, which turns the largest positive weight into the largest negative one.

*Adapted from the 01 Edu subject [NumPy, exercise 8 (Wine)](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/00-Piscines/piscine-ai/quest-01-python-data-tooling/numpy), rewritten for this course.*
