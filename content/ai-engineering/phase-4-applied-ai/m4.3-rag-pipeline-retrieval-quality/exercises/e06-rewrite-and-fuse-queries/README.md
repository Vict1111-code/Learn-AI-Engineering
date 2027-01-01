# E06. Rewrite the question, search several ways, fuse the lists

**Scenario.** A hospital in Ibadan has a RAG assistant for its nurses, built on its ward procedures. The search is good, but the questions are hard: nurses write "NPO rules for kids?" (the documents say "nil by mouth"), and in a chat they ask "and for adults?" right after a question about children. Lesson 3 names the cures: expand abbreviations, turn a follow-up into a question that stands on its own, and search with a few versions of the question and fuse the results (*RAG fusion*). You build the three pieces. The "small cheap model" that rewrites follow-ups is a fake here: a function the tests give you.

Only the Python standard library is needed.

**Task.**

- `expand_abbreviations(query, table)`: `table` maps lower-case abbreviations to their meaning, such as `{"npo": "nil by mouth"}`. Replace every **whole word** of the query that is in the table, in any case, with `word (meaning)`, keeping the word as the user wrote it: `"NPO rules?"` becomes `"NPO (nil by mouth) rules?"`. Words that only contain an abbreviation (`"NPOs"`) are left alone.
- `is_follow_up(message)`: `True` if the message, in lower case and stripped, starts with `"and "` or `"what about "`, or contains one of the whole words `it`, `that`, `this`, `they`, `them`.
- `standalone_query(history, message, rewrite)`: `history` is the list of the user's earlier questions, oldest first.
  - If the message is not a follow-up, or there is no history, return the message as it is and do **not** call `rewrite`.
  - Otherwise call `rewrite(prompt)` **once**, where the prompt contains the last earlier question and the message, and return the reply stripped. If the reply is empty or longer than 200 characters, return the message instead (a rewriter that rambles is worse than none).
- `fuse(rankings, k, c=60)`: reciprocal rank fusion. `rankings` is a list of lists of ids, best first. Each id gets the sum over the lists of `1 / (c + rank)`, with ranks from 1; if an id appears twice in one list, only its first place counts. Return the `k` best ids, ties by id.
- `multi_query_search(variants, search, k, per_query=10)`: drop repeated variants (compared stripped and in lower case, keep the first), call `search(variant, per_query)` once per remaining variant (it returns a list of ids), fuse the lists, and return `(ids, number_of_searches)`.

**Why this is a piece of the project.** The project asks you to improve one step at a time and measure each. Query rewriting and fusion are cheap steps to try first, and `number_of_searches` tells you what they cost.

**What if** you sent "and for adults?" to the search unchanged? It would match every passage that contains "adults", from visiting hours to vaccination, and the assistant would confidently answer a question nobody asked. A follow-up is not a search query until it is rewritten.
