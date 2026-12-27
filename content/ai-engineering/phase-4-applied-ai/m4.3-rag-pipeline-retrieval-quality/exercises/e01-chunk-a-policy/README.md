# E01. Chunk a policy so every piece makes sense on its own

**Scenario.** A microfinance bank's lending policy is a long Markdown file with headings, paragraphs and tables. Before it can be searched, it must become chunks that keep their section's name, never cut a table, and never exceed the embedding model's limit. You write the chunker that the project will use.

Only the Python standard library is needed. A "token" here is a word (`text.split()`); the project swaps in a real tokenizer.

**Task.**

- `window_chunks(text, size, overlap)`: split the words of `text` into windows of `size` words, each starting `size - overlap` words after the previous one, and stop after the window that reaches the end. Return a list of strings. `overlap` must be at least 0 and smaller than `size`, otherwise raise `ValueError`. Empty text gives `[]`.
- `parse_sections(markdown)`: return a list of `(heading_path, blocks)` in document order, where `heading_path` is a list of the headings above (a `#` heading is level 1, `##` level 2, and so on) and `blocks` is the list of text blocks in that section. A **block** is a run of non-empty lines between blank lines, joined with `"\n"`. Text before the first heading has the path `[]`. A section with no blocks is not listed.
- `chunk_document(doc_id, markdown, max_words, overlap)`: return a list of dicts `{"id", "doc_id", "heading", "text"}`:
  - `heading` is the path joined with `" > "`.
  - Inside one section, put consecutive blocks into the same chunk while the chunk stays within `max_words` words (count the words of the text only, not the heading).
  - A block that is a **table** (every line starts with `|`) is never split, even if it is longer than `max_words`; it becomes its own chunk.
  - Any other block longer than `max_words` is split with `window_chunks(block, max_words, overlap)`.
  - `id` is `f"{doc_id}#{n}"` with `n` counting chunks from 0 in order.
  - Chunks never mix two sections.

**What if** the chunker cut the exclusions table away from its heading? The table's chunk would no longer say what the table is about, and a question about exclusions would find the wrong passage. The tests check that tables stay whole and carry their heading.
