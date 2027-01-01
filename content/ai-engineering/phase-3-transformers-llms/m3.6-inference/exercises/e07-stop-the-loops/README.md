# E07. Stop the loops

**Scenario.** A customer-service bot for a bus company in Enugu is run with greedy decoding, because the answers must be the same every time. Then a passenger screenshots a reply that says "your bus leaves at 6 am, your bus leaves at 6 am, your bus leaves at 6 am…". Greedy text falls into loops. Besides the samplers of E01, serving engines offer two more tools: a **repetition penalty** that makes tokens already used less likely, and **stop sequences** that cut the text where it should end. You write both, and two numbers to measure how repetitive a text is.

Only NumPy is needed. Tokens are integers.

**Task.**

- `repetition_penalty(logits, previous, penalty)`: returns **new** logits (do not change the input). For every token id that appears in `previous` (count each id once, however often it appears), divide its score by `penalty` if the score is positive, and multiply it by `penalty` otherwise. This is the rule that Hugging Face `transformers` uses: it always moves the score down for `penalty > 1`. Raise `ValueError` unless `penalty > 0`.
- `repeated_ngram_share(tokens, n)`: of all `n`-grams in `tokens` (windows of `n` tokens, overlapping), the share that already appeared earlier in the same list. `0.0` if there are fewer than `n` tokens.
- `distinct_n(tokens, n)`: the number of different `n`-grams divided by the number of all `n`-grams. `0.0` if there are none.
- `cut_at_stop(text, stops)`: returns `(text, stopped)`. If any string in `stops` occurs in `text`, cut the text just before the **earliest** occurrence, and `stopped` is `True`. Otherwise return the text unchanged and `False`. Empty strings in `stops` are ignored.

**Why this is a piece of the project.** Your fast GPT must still write exactly the same text as before (the project's main test). Measure `repeated_ngram_share` on its samples too: a cache bug often shows up first as strange loops.

**What if** the penalty is very strong, say 3? The model avoids every word it has used, including "the", "and" and the name of the customer. Text becomes odd in a new way. Values from 1.1 to 1.3 are usual.

**What if** the penalty only looks at the last four tokens, as in the tests? The loop 1, 2, 3 becomes a longer loop 1, 2, 3, 4, 5. The text repeats less, but it still repeats. A penalty is a patch; the tests make you measure how much it helps, not whether it helps.
