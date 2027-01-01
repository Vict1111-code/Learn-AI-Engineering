# E08. The language bill
**Scenario.** A health hotline in Abuja answers questions in English, Hausa, Igbo, Yoruba and Pidgin. Finance asks one question: "What does each language cost us per month, and did the new tokenizer help?" You have the token count of the same leaflet in every language, before and after the change. You turn those counts into the numbers that a manager can decide with.

**Task.** `counts` is a dict from a language code to the number of tokens of the same document, for example `{"en": 1200, "yo": 3100}`.

- `ratios(counts, base="en")`: a dict from each language to its count divided by the count of `base`. Raise `KeyError` if `base` is missing, and `ValueError` if its count is 0.
- `monthly_bill(counts, requests, price_per_million)`: a dict from each language to the cost of `requests` requests per month, each with that many tokens, at `price_per_million` per million tokens.
- `copies_that_fit(counts, context, reserve)`: a dict from each language to how many whole copies of the document fit into `context - reserve` tokens (the reserve is kept for the answer). Raise `ValueError` if `reserve >= context`.
- `reduction(before, after)`: a dict from each language that is in both to the percentage of tokens saved, `100 * (before - after) / before`, rounded to one decimal. A negative number means the text got *longer*.
- `failed_targets(before, after, targets)`: `targets` maps a language to the smallest reduction it must reach, in percent. A negative target such as `-15` means "at most 15% longer". Return the **sorted** list of languages that miss their target. A language in `targets` that is missing from `before` or `after` also fails.

**Why this is a piece of the project.** Part C of the project has exactly such a table of targets. With this function your report checks itself: an empty list from `failed_targets` means that you have met every target.

**What if** only the English number gets worse, by 8%? The bill for English users rises a little, and the bill for Yoruba users falls by more than half. Put both numbers in front of the people who decide. Which one matters more depends on who the users are.
