# E01. Look inside a model
**Scenario.** A colleague says the model "knows" that Abuja is the capital of Nigeria. You want to see what that means in numbers: which tokens the model expects next and how likely each one is, how probable a whole answer is, and where its attention goes. With `transformers`, every open model gives you exactly these numbers. You write the three tools you will use again and again.

This exercise needs PyTorch and `transformers`, and runs on your own computer. The tests build a tiny model with random weights, so they need no download. In the lessons you use the same functions on SmolLM2.

**Task.** `model` is a causal language model from `transformers` and `tokenizer` its tokenizer.

- `next_tokens(model, tokenizer, prompt, k=5)`: one forward pass without gradients. Returns the `k` most likely next tokens as a list of `(text, probability)`, most likely first. `text` is `tokenizer.decode([token_id])`, and the probability is a Python `float`.
- `continuation_logprob(model, tokenizer, prompt, continuation)`: the log-probability of the whole `continuation` after the `prompt`, in nats. Use the token ids `tokenizer(prompt).input_ids` followed by `tokenizer(continuation, add_special_tokens=False).input_ids`, and add up the log-probabilities of the continuation's tokens only. Raise `ValueError` if the continuation has no tokens.
- `attention_on_first(model, tokenizer, text, skip=4)`: for each layer, the mean share of attention that goes to the **first** token, averaged over all heads and over the query positions from `skip` on. Returns a list of floats, one per layer. Ask the model for its attention weights with `output_attentions=True`.

**What if** you load a model with its default fast attention? Some fast attention code never builds the table of weights, so `attentions` comes back empty. Load the model with `attn_implementation="eager"` when you want to look inside.
