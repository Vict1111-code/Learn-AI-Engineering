# E04. One report for a RAG system: retrieval, faithfulness and refusals

**Scenario.** Your help-centre assistant has a golden set of questions: some answerable (with the passages that contain the answer), some unanswerable on purpose. After every change you run all of them and need one report that says whether the right passages were sent, whether the answers stick to those passages, and whether the system refuses when it should. You write the scoring code; the project runs it against the real pipeline.

Only the Python standard library is needed.

**Task.** `STOP` is the given set of stop words. A golden row is `{"qid", "question", "relevant": [passage ids], "answerable": bool}`. A result is `{"qid", "sent": [passage ids sent to the model, in order], "answer": text, "refused": bool, "citations": [(sentence, [passage ids])]}`.

- `content_words(text)`: lower-cased runs of letters and digits, minus `STOP`, as a set.
- `support(sentence, passages_text)`: the share of the sentence's content words that appear in the combined content words of `passages_text` (a list of strings). A sentence with no content words has support 1.0.
- `faithfulness(result, texts, threshold=0.6)`: `texts` maps passage id to text. Over the result's `citations`, the share of sentences whose support against **their cited passages** is at least `threshold`. A sentence that cites nothing counts as unsupported. With no citations, return `None` (nothing to score: a refusal).
- `context_recall(row, result)`: share of `row["relevant"]` found in `result["sent"]`; `None` for unanswerable rows.
- `report(golden, results, texts, threshold=0.6)`: return
  - `context_recall`: average over answerable rows (ignore `None`).
  - `faithfulness`: average over results where it is not `None`.
  - `refusal_rate_unanswerable`: share of unanswerable rows that were refused.
  - `false_refusal_rate`: share of answerable rows that were refused.
  - `missing_context`: sorted qids of answerable rows with context recall 0.
  - `unfaithful`: sorted qids whose faithfulness is below 1.0.
  - A golden row with no result counts as sent nothing, refused, no citations.

**What if** you averaged faithfulness over every row, counting refusals as 0? A system that correctly refuses unanswerable questions would look less faithful than one that invents answers. Refusals are scored by the refusal rates instead.
