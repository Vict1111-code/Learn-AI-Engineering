# E01. Will it fit?
**Scenario.** Your team rents GPUs by the hour. Somebody starts a run, it dies after two minutes with "out of memory", he halves the batch, starts again, and so on, all afternoon. You write a small calculator that answers the question *before* the meter runs.

**Task.** All sizes are in bytes. The sizes of the types are `float32` 4, `float16` 2, `bfloat16` 2, `int8` 1.

- `weight_bytes(params, dtype)`: raise `ValueError` for an unknown type.
- `training_budget(params, activations_per_example, batch, optimizer, mixed=False)`: a dict with the keys `weights`, `gradients`, `optimizer`, `activations` and `total`.
  - weights and gradients: `float32`, so 4 bytes per parameter each
  - optimizer: `"sgd"` keeps nothing, `"momentum"` one `float32` number per parameter, `"adam"` two. Anything else raises `ValueError`
  - activations: `activations_per_example` is the *number of values* kept for the backward pass. They take 4 bytes each. With `mixed=True` they take 2, and the `weights` entry grows by 2 bytes per parameter, for the half-precision copy
- `largest_batch(memory, params, activations_per_example, optimizer, mixed=False, reserve=0.1)`: the largest batch for which the total is at most `(1 - reserve) * memory`. Return 0 if not even one example fits.
- `inference_bytes(params, dtype)`: weights times 1.2, a common rule of thumb, rounded to an `int`. No gradients, no optimizer.
- `human(n)`: for example `"512 B"`, `"1.5 KB"`, `"23.4 GB"`. Steps of 1,000, one digit after the point, except for plain bytes. The largest unit is `TB`.

**What if** you planned with the size of the file on disk? A model with 1 billion parameters is a 4 GB file. Training it with Adam takes 16 GB before the first example is even loaded.
