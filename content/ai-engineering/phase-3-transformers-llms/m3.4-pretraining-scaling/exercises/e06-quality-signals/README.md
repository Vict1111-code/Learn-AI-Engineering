# E06. Signals of good text
**Scenario.** After deduplication, your crawl of Nigerian forums and news pages still holds junk: lists of keywords for search engines, pages where one line ("Click here to read more") repeats forty times, and long runs of product codes. Big teams filter such pages with a few cheap rules over word counts. One of the best-known rules is surprising: real prose in English is full of small, boring words like *the*, *of* and *and*. A page without them is usually not written for people.

Only the Python standard library is needed.

**Task.**

- `words(text)`: the words of the lowercased text, `re.findall(r"\w+", text.lower())`.
- `stopword_share(text, stopwords)`: the share of the words that are in `stopwords`. 0.0 for a text without words.
- `duplicate_line_share(text)`: look at the lines that are not empty after `strip()`. Return the share of them that repeat an **earlier** line (compared after `strip()`). 0.0 if there is no such line.
- `top_bigram_share(text)`: all pairs of neighbouring words (overlapping). Return the count of the most frequent pair divided by the number of pairs. 0.0 if there is no pair.
- `check(text, stopwords, min_words=50, min_stopwords=0.05, max_duplicate_lines=0.3, max_top_bigram=0.2)`: returns `(keep, reasons)`. `reasons` is a list of the rules the text breaks, in this order, with exactly these words: `"too short"` (fewer than `min_words` words), `"too few stop words"`, `"repeated lines"`, `"repeated phrase"`. The two limits with `max_` are broken only when the share is **above** the limit. `keep` is `True` when the list is empty.

**Why this is a piece of the project.** The data section of your plan must say which filters you use and why. These four are the cheapest ones, and they are easy to explain.

**What if** the page is in Hausa or Yoruba? An English stop word list throws all of it away. Use one list per language, or first detect the language. Every filter is a decision about whose text the model sees.

*Adapted from the 01 Edu subject [Natural Language Processing, exercises 4 and 7](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/natural-language-processing), rewritten for this course.*
