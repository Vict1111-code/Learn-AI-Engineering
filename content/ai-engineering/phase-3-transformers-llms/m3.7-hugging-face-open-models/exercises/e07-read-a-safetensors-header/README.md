# E07. Read a safetensors header

**Scenario.** A partner sends your team a fine-tuned model as one `model.safetensors` file of several gigabytes, and asks whether it is "the 1.7B one". You do not want to load it to find out. You do not even have to: a safetensors file starts with a short table of contents. The first 8 bytes say how long the table is, the table is JSON, and it lists every tensor with its type, its shape and where its bytes are. You read it, count the parameters, and check that the file is not broken, all without touching the numbers.

Only the Python standard library is needed (`struct` and `json`).

**The format.** 8 bytes: the length `n` of the header, an unsigned 64-bit integer, little-endian (`struct.unpack("<Q", data[:8])`). Then `n` bytes of UTF-8 JSON: a dictionary from tensor names to `{"dtype": ..., "shape": [...], "data_offsets": [begin, end]}`, and perhaps one entry `"__metadata__"` with a dictionary of strings. The offsets count from the first byte **after** the header. Then the data. `DTYPE_BYTES` in the starter gives the size of one number of each type.

**Task.**

- `read_header(data)`: `data` is the file's bytes (in the tests, a small invented file). Returns `(tensors, metadata)`: the dictionary without `"__metadata__"`, and the metadata (or `{}`). Raise `ValueError` if the file is shorter than 8 bytes, the header length goes past the end of the file, or the header is not valid JSON.
- `count_parameters(tensors)`: the total number of numbers: the product of each shape, summed. A shape `[]` is one number.
- `bytes_by_dtype(tensors)`: a dictionary from each dtype to the bytes it needs (numbers times `DTYPE_BYTES`).
- `problems(tensors, data_bytes)`: a sorted list of the names of tensors whose byte range is wrong. A range is wrong if `end − begin` is not the number of numbers times the size of the dtype, if the dtype is unknown, or if it goes past `data_bytes`, the length of the data part. Also add the name `"<gaps>"` if the ranges, sorted by `begin`, do not cover `0 … data_bytes` exactly, one after the other, with no gap and no overlap.

**Why this is a piece of the project.** The project starts by checking that you have the model you think you have. A parameter count from the file itself is stronger evidence than a name on a web page.

**What if** the header says `F32` but the model card says bf16? The file is twice as big as it needs to be, and the person who saved it forgot to convert it. It still works, but it needs twice the download and twice the memory until you load it as bf16.
