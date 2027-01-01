# E05. ROUGE and BLEU: similar words, different meaning

**Scenario.** A vendor offers Kora Home a dashboard that scores every assistant answer against the reference answer with ROUGE and BLEU. Before anyone trusts it, you write small versions of both metrics yourself, run them on answers that people have already judged, and list where the word overlap and the human verdict disagree. You expect two kinds: answers that copy the reference's words but say the opposite, and correct answers in other words.

Only the Python standard library is needed (`re`, `math`, `collections.Counter`).

**Task.** In `solution.py`.

- `tokens(text)`: the lowercase runs of letters `a`-`z` and digits, `re.findall(r"[a-z0-9]+", text.lower())`.
- `lcs_len(a, b)`: the length of the longest common subsequence of two lists (items in the same order, not necessarily next to each other). Use the usual table, row by row.
- `rouge_l(output, reference)`: with `m` the LCS length of the two token lists, precision `m / len(output tokens)`, recall `m / len(reference tokens)`, return their F1 rounded to 4 places; `0.0` when `m` is 0.
- `bleu1(output, reference)`: clipped unigram precision (each output word counts at most as often as it appears in the reference, divided by the number of output tokens) times the brevity penalty: `1` if the output has at least as many tokens as the reference, otherwise `exp(1 - len(reference) / len(output))`. Round to 4 places; `0.0` for an empty output.
- `disagreements(cases, high=0.7, low=0.3)`: each case has `id`, `output`, `reference` and `correct` (a person's verdict). Return `{"high_but_wrong": [...], "low_but_right": [...]}`: the ids, in order, with ROUGE-L at least `high` but `correct` False, and with ROUGE-L below `low` but `correct` True.

**Why this is a piece of the project.** The project's judge must beat the cheap baselines. These two lists are the evidence you put in the report for why word overlap cannot score policy answers.

**What if** the answer adds one word, "not"? ROUGE-L stays above 0.85 and the meaning flips. Overlap metrics have no idea which words matter.

**What if** you need a score for a translation of a fixed help text? There, staying close to the reference wording is the goal, and ROUGE or BLEU are reasonable cheap checks, next to a person's review of a sample.
