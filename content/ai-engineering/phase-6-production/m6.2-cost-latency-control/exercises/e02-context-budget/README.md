# E02. Fit the context to a token budget

**Scenario.** Every request sends the system prompt, some conversation history, some retrieved chunks and the question. Long conversations and generous retrieval make prompts slow and expensive, and past a point they make answers worse. You write the function that decides what goes in, within a budget, in a sensible order of priority.

Only the Python standard library is needed (`math`).

**Task.** In `solution.py`.

- `count_tokens(text)`: a rough count, `math.ceil(len(text.split()) * 4 / 3)` (about 4 tokens for every 3 English words). `""` is 0.
- `fit_context(system, history, chunks, question, budget, reserve_output, min_recent=2)`:
  - `history` is a list of earlier messages (strings), oldest first; `chunks` is a list of `(text, score)`.
  - The input may use at most `budget - reserve_output` tokens, so the answer has room.
  - The system prompt and the question always go in. If they alone do not fit, raise `ValueError`.
  - Then add, in this order of priority, each item only if it still fits (skip an item that does not fit and try the next):
    1. the `min_recent` most recent history messages, newest first;
    2. the chunks, highest score first (ties: earlier in the list first);
    3. the older history messages, newest first.
  - Return `{"system", "history", "chunks", "question", "tokens"}` where `history` keeps the chosen messages in their original order (oldest first), `chunks` lists the chosen chunk texts best first, and `tokens` is the total input tokens used.

**What if** you cut from the front of the prompt instead, as a naive truncation does? You would drop the system prompt first, the one part every request needs, and the assistant would forget its rules exactly when conversations get long.
