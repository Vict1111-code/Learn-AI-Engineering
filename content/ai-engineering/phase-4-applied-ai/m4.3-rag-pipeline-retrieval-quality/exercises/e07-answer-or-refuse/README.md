# E07. The whole answer step: retrieve, prompt, check, or refuse

**Scenario.** A pension fund administrator in Accra lets members ask questions about their scheme's rules. Lessons 1 and 4 give the shape of a safe answer step: find passages, refuse **without calling the model** when nothing good was found, number the passages, ask for citations, and check the answer before a member sees it, dropping any sentence that cites a source that was never sent. You wire these steps into one function and test it with a fake retriever and a fake model, so every branch is covered without an API key.

Only the Python standard library is needed.

**Task.** `REFUSAL = "I could not find this in the scheme rules."`. A passage is `{"id", "text"}`.

- `split_answer(text)`: split an answer into sentences after `.`, `!` or `?` followed by whitespace, and return a list of `(sentence, [numbers])` where the numbers are every `[n]` citation in the sentence, as `int`s in order.
- `answer(question, retrieve, model, min_score=0.5, max_passages=3)`:
  1. `retrieve(question)` returns a list of `(passage, score)`, best first. Keep those with `score >= min_score`, at most `max_passages`.
  2. If none is left, return a refusal **without** calling the model.
  3. Build two messages: a system message that contains `REFUSAL` word for word and says to cite sources as `[n]`, and a user message listing the passages as `[1] text`, `[2] text` ... (one per line), then a blank line and `Question: ` with the question. Call `model(messages)` once.
  4. If the reply, stripped, equals `REFUSAL`, return a refusal.
  5. Keep the sentences that have at least one citation and whose citations are **all** between 1 and the number of passages sent. Count the others as `dropped`. If no sentence is kept, return a refusal.
- Every return value is a dict `{"answer", "sources", "refused", "dropped", "model_calls"}`:
  - a refusal has `answer = REFUSAL`, `sources = []`, `refused = True`;
  - otherwise `answer` is the kept sentences joined with one space, and `sources` the ids of the cited passages in order of first citation, without repeats.
  - `dropped` is 0 unless step 5 dropped sentences; `model_calls` is 0 or 1.

**Why this is a piece of the project.** The project's policy assistant must cite, refuse honestly and never show an invented source. This function is its spine; the project adds the real search, the real model and the evaluation around it.

**What if** you showed the model's answer as it came back? The fake model in the tests does what real ones sometimes do: it cites `[4]` when only three passages were sent. A member would see a rule with a source that does not exist, and might act on it. The check costs one loop; the mistake can cost a member their pension claim.
