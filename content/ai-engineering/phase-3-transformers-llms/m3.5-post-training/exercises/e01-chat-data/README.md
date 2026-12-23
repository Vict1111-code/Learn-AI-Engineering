# E01. Turn chats into training data
**Scenario.** Your team has 50,000 good conversations from customer support, and wants a base model to learn from them how to answer. A model learns only from rows of token numbers. So every chat has to become exactly such a row, with one more thing: a mark on each token that says whether it counts for the loss. If that mark is wrong, the model learns to write the *questions* of your customers. You write the formatter.

Only the Python standard library is needed.

**The template.** Each message becomes its role token, the text, and `<|end|>`:

```
<|system|>You help farmers.<|end|><|user|>When do I plant maize?<|end|><|assistant|>At the start of the rains.<|end|>
```

`encode_text` and the ids of the special tokens are given in the starter. Text is encoded as UTF-8 bytes, so each byte is one token, and the special tokens have the numbers 256 to 260.

**Task.** A chat is a list of dictionaries with `role` and `content`.

- `check(messages)`: raise `ValueError` unless: roles are only `system`, `user` and `assistant`; a system message, if present, comes first and only once; then user and assistant take turns, starting with user; there is at least one user message; and no text contains one of the special token strings.
- `render(messages, add_generation_prompt=False)`: the template as a string. With `add_generation_prompt=True`, add `<|assistant|>` at the end, so that the model knows it is its turn. Call `check` first.
- `encode_chat(messages)`: returns `(ids, labels)`, two lists of the same length. `labels` is `-1` where the token does **not** count. Only the text of assistant messages and the `<|end|>` after each of them count. The role token `<|assistant|>` itself does not: it is written by the program, not by the model. The last message must be from the assistant.
- `fit(messages, max_tokens)`: if the encoded chat is too long, remove the oldest user and assistant **pair** after the system message, again and again, until it fits. Returns the shorter chat, or `None` if even the last pair does not fit.
- `pack(examples, length)`: `examples` is a list of `(ids, labels)`. Put them into rows of exactly `length` tokens, in order, starting a new row when the next example does not fit. An example is never split. Fill the rest of each row with `PAD` and labels `-1`. Raise `ValueError` for an example that is longer than `length`. Returns a list of `(ids, labels)`.
- `trained_share(rows)`: the share of all tokens in the rows that count.

**What if** you let the user's text count too? The model learns to continue in either role. In use, it answers, and then writes the next question of the customer itself, and answers that too.
