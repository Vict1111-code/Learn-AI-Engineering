# E05. Pick the passages a question needs, and keep them in reading order

**Scenario.** The claims policy is 4,000 words in 40 passages, and the assistant's budget leaves room for about a quarter of it. Sending the first ten passages is the "cut" approach, and it fails every question about section 7. Before you add embeddings, you want a cheap, explainable baseline: count the words of the question and of each passage (a bag of words), keep the passages that share the most words with the question within the budget, and send them in the order they appear in the policy, with the question last, as lesson 2 recommends.

Only the Python standard library is needed. Token counts are given.

**Task.** In `solution.py`:

- `STOP_WORDS`: a set containing at least `{"a", "an", "the", "is", "are", "was", "of", "to", "in", "on", "for", "and", "or", "my", "i", "it", "what", "how", "do", "does", "can", "if", "be", "by", "with"}`.
- `bag_of_words(text)`: lowercase the text, turn every character that is not a letter `a` to `z` or a digit into a space, split, drop stop words, and return a dict from each word to its count. (No stemming here.)
- `overlap(question, passage)`: the number of **distinct** words of the question's bag that are also in the passage's bag.
- `pick(question, passages, budget)`: `passages` is a list of dicts with `id`, `text` and `tokens`. Rank them by overlap, highest first; equal overlaps keep their list order. Go down the ranking and keep a passage if its tokens still fit in what is left of `budget`; if it does not fit, skip it and try the next (a smaller one may fit). Never keep a passage with overlap 0. Return the kept ids **in their original list order**.
- `build_prompt(question, passages, budget)`: the kept passages in their original order, each as `<document id="ID">` + newline + text + newline + `</document>`, then a last line `Question: ` + question, all joined with `"\n"`. If nothing is kept, the prompt is just the question line.

**Why this is a piece of the project.** Part A puts "the relevant part" of the policy and the thread into each call. This is the simplest way to choose it, and it is the baseline your better retrieval has to beat in the REPORT. Its output is also easy to audit: for any wrong answer you can see which passages were sent and why.

**What if** you kept the passages in ranking order instead of reading order? A passage that says "the limits in section 4 apply" can then come before section 4, and the model reads a rule before the thing it refers to. Reading order keeps the policy's own logic.

**What if** the question uses other words than the policy ("broken" where the policy says "damaged")? Word overlap finds nothing, and that is the honest limit of this method. It is the reason for embeddings (Module 4.2) and hybrid search (Module 4.3), and why your REPORT should show which questions the baseline misses.

*Adapted from the 01 Edu subject [NLP, exercise 7 (bag of words)](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/00-Piscines/piscine-ai/quest-05-nlp-and-computer-vision/nlp), rewritten for this course.*
