# E03. Read a model before you download it
**Scenario.** Your manager forwards a link to a model on the Hugging Face Hub: "Can we use this in our product, and will it run on our server?" Two small files answer most of that before you download gigabytes: the **model card** (`README.md`), whose header says the licence and where the model comes from, and `config.json`, which tells you the size of every part. You write the reader.

Only the Python standard library is needed.

**Task.**

- `card_header(text)`: a model card starts with a header between two lines `---`. Read the simple form used by most cards: `key: value` lines, and lists written as `key:` followed by lines `- item`. Remove quotes around values. Returns a dictionary, with lists as Python lists. A card without a header gives `{}`.
- `license_answer(header, commercial)`: a first answer to "may we use it?", **not** legal advice:
  - `"yes"` for `apache-2.0`, `mit`, `bsd-3-clause` and `bsd-2-clause`.
  - `"no"` when `commercial` is true and the licence ends with `-nc-4.0` or `-nc-sa-4.0` (non-commercial). Otherwise those give `"yes"`.
  - `"read the terms"` for anything else, including a missing licence, `other`, and the model-specific licences of some families.
- `parameters_from_config(config)`: the number of parameters of a Llama-style decoder from its `config.json` (a dictionary). Per layer: attention with `num_attention_heads` query heads and `num_key_value_heads` key and value heads of `head_dim` numbers each (if `head_dim` is missing, `hidden_size / num_attention_heads`), the output matrix, a gated feed-forward part of width `intermediate_size`, and two norms. Then the token table, a second table for the output unless `tie_word_embeddings` is true, and the last norm. Attention biases for the query, key and value matrices are present if `attention_bias` is true, or if `model_type` is `qwen2`.
- `kv_bytes_per_token(config, bytes_per_number=2)`: the cache that one token needs, over all layers.
- `weights_gb(config, bits=16)`: the size of the weights in gigabytes of 10⁹ bytes.

The tests use the real config files of SmolLM2-135M and Qwen2.5-0.5B. Your counts must match the models exactly.

**What if** the vocabulary in the config is larger than the tokenizer's? Qwen2.5 has 151,936 rows in its token table and 151,665 tokens. The extra rows are padding, so that the table has a size that suits GPUs. Count the config, not the tokenizer.
