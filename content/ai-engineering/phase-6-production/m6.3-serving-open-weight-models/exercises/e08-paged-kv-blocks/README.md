# E08. The KV cache in pages

**Scenario.** Kora's first model server reserved KV cache memory for the **longest** possible conversation, 4,096 tokens, the moment a request arrived. Most conversations use a few hundred tokens, so most of that memory sat empty, and the GPU refused new users while it was mostly unused. Lesson 2 describes the fix that vLLM made popular, **PagedAttention**: keep the KV cache in small fixed-size blocks, give a sequence a new block only when its last one is full, and give all its blocks back when it ends. You write that allocator and measure the waste both ways.

Only the Python standard library is needed (`math`).

**Task.** In `solution.py`.

A class `BlockAllocator(total_blocks, block_size=16)`, where a block holds the keys and values of `block_size` tokens:

- `free_blocks()`: how many blocks no sequence holds.
- `add(seq_id, prompt_tokens)`: a new sequence arrives with its prompt. It needs `ceil(prompt_tokens / block_size)` blocks. If they are free, take them and return `True`; otherwise return `False` and change nothing. Raise `ValueError` if `seq_id` is already there or `prompt_tokens < 1`.
- `append(seq_id, n=1)`: the sequence produced `n` more tokens. Take only the extra blocks that the new total needs. If they are not free, return `False` and change nothing (the engine must then pause or evict a sequence). Raise `KeyError` for an unknown sequence.
- `release(seq_id)`: the sequence ended. Free its blocks and return how many; `0` for an unknown id.
- `wasted_slots()`: over all live sequences, the token slots inside their blocks that are still empty.

And `reserved_waste(lengths, max_len)`: the empty token slots if every sequence in `lengths` had reserved `max_len` slots up front.

Keep two dicts, `self.tokens` and `self.blocks`, from sequence id to tokens stored and blocks held; the tests look at `self.tokens`.

**Why this is a piece of the project.** Your plan's "sequences per GPU" (exercise 1) assumes the memory is used well. With reservation, eight live conversations here waste 29,500 token slots; with 16-token blocks they waste 44, because only the last block of each sequence can be partly empty. Memory freed this way holds more sequences, which is where most of the 2 to 4 times throughput reported in the vLLM paper comes from.

**What if** the blocks were much bigger, say 1,024 tokens? Fewer blocks to track, but each short conversation would waste most of its only block, and you are back near reservation. Much smaller blocks waste almost nothing but mean more bookkeeping for the attention kernel. vLLM uses 16 tokens per block by default.

**What if** `append` fails in the middle of a busy hour? The GPU is full. A real engine **preempts** a sequence: it frees that sequence's blocks and later recomputes or reloads them. Lesson 5 says to watch preemptions, because a rising count means you need more memory, fewer sequences or shorter contexts.
