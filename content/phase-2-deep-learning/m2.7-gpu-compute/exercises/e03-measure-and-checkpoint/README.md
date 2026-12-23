# E03. Measure what is kept, then keep less
**Scenario.** Your estimate says 5 GB and the GPU says 9. Who is right? You do not need a GPU to find out. PyTorch can tell you, on any laptop, exactly which tensors it stores for the backward pass. Then you use a trick that stores far fewer of them, and pays with time.

**Task.**

- `saved_bytes(fn, exclude=())`: run `fn()` and return how many bytes PyTorch keeps for the backward pass.
  - Use `torch.autograd.graph.saved_tensors_hooks(pack, unpack)`. `pack` is called for every stored tensor.
  - Several stored tensors can share the same memory. Count each `tensor.untyped_storage()` only once, by its `data_ptr()`, with its full `nbytes()`.
  - Do not count the memory of the tensors in `exclude`. Pass the parameters there, because they exist anyway.
  - Keep the tensors alive until `fn()` has finished. Otherwise a freed address may be used again and be counted as the same.
- `CheckpointedStack(blocks, every)`, a `nn.Module` that runs a list of modules one after the other. Group them in segments of `every` blocks, and run each segment with `torch.utils.checkpoint.checkpoint(..., use_reentrant=False)`. Then only the input of each segment is kept, and the rest is computed again in the backward pass. With `every=0`, or in evaluation mode, run everything normally. The blocks must be registered.
- `best_segment(n)`: with `n` equal blocks in segments of `k`, about `n / k` segment inputs plus the `k` blocks of *one* segment must be in memory at the same time. Return the `k` from 1 to `n` that makes `ceil(n / k) + k` smallest. The smallest `k` if there are several.

**What if** there is dropout inside a segment? The second computation must drop the *same* values, or the gradient would be wrong. PyTorch saves the random state for you. One of the tests checks it.
