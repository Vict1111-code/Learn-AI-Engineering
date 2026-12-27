# E02. Generate, the Hugging Face way
**Scenario.** `model.generate` is the one call behind most open-model demos. It has dozens of settings, and some of them are silently ignored unless others are set too. Before you trust it, you check it against your own loop from Module 3.6, and you make sure that two runs with the same seed give the same text, so that a comparison between settings is a comparison and not luck.

This exercise needs PyTorch and `transformers`, and runs on your own computer. The tests build a tiny model and a tokenizer with a chat template, without any download.

**Task.**

- `chat_inputs(tokenizer, messages)`: the token ids of a conversation in the model's own chat template, ready for the model to answer. Use `apply_chat_template` with `add_generation_prompt=True`, and return a dictionary with `input_ids` and `attention_mask`, both tensors of shape `(1, t)`.
- `greedy_by_hand(model, input_ids, n)`: your own loop, without a cache: `n` times, run the model on all ids so far and append the most likely token. Returns the ids, prompt included, shape `(1, t + n)`. It must give exactly what `model.generate` gives without sampling.
- `generate_text(model, tokenizer, inputs, max_new_tokens, seed, **settings)`: set `torch.manual_seed(seed)`, call `model.generate(**inputs, max_new_tokens=..., pad_token_id=tokenizer.pad_token_id, **settings)`, and return only the **new** text, decoded with `skip_special_tokens=True`.
- `compare_settings(model, tokenizer, inputs, settings, seed=0, max_new_tokens=20)`: `settings` maps a name to a dictionary of settings. Returns a dictionary from the same names to the texts, all with the same seed.

**What if** you pass `temperature=0.7` without `do_sample=True`? It depends on the model. `generate` starts from the model's `generation_config.json`. SmolLM2 has no sampling settings there, so it decodes greedily and only warns: your comparison shows two identical texts under two names. Qwen2.5-0.5B-Instruct sets `do_sample` to true there, so the same call samples. Write `do_sample` explicitly in every setting. One test checks that your code passes the settings on exactly as given.
