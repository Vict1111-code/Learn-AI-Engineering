# E07. Word error rate: how good is the transcript?

**Scenario.** A courier company wants to summarise its support calls with a model. The calls go through speech recognition first, and lesson 5 says to measure the transcripts on **your** audio before you trust them: Nigerian place names, order numbers and phone lines are where generic models slip. You have twenty calls that a person transcribed by hand. You write the word error rate (WER) check that compares the machine's transcript with the person's, and that also counts errors on the words that matter most to the business, because a wrong "the" is harmless and a wrong "Ikeja" sends a rider to the wrong place.

Only the Python standard library is needed.

**Task.** In `solution.py`:

- `words(text)`: lowercase, turn every character that is not a letter `a` to `z`, a digit or an apostrophe into a space, and split. (`"Ikeja, 12:30!"` → `["ikeja", "12", "30"]`.)
- `align(reference, hypothesis)`: both are strings. Using `words`, compute the smallest number of word **substitutions**, **deletions** (a reference word missing from the hypothesis) and **insertions** (an extra word in the hypothesis) that turn the hypothesis into the reference, with the classic edit-distance table where each of the three costs 1. Return `{"substitutions", "deletions", "insertions", "errors", "ref_words"}`. When several alignments have the same number of errors, prefer, at each step from the end, a match or substitution, then a deletion, then an insertion (this fixes the counts in the tests).
- `wer(reference, hypothesis)`: `errors / ref_words`, rounded to 3 places. If the reference has no words: 0.0 when the hypothesis has none either, else 1.0.
- `keyword_misses(reference, hypothesis, keywords)`: the list of keywords (compared after `words`, one word each) that appear in the reference more times than in the hypothesis, in the order of `keywords`. A cheap check on the words that matter.

**Why this is a piece of the project.** The project's claims come with receipts, not audio, so this is a piece of the module rather than the project. It trains the habit the project needs everywhere: before a cheap conversion (OCR, speech to text, a summary) feeds your context, measure what it loses on your own data.

**What if** the WER is 8 percent, which sounds good, but every error is in an address? The summary would still send riders to the wrong place. That is why `keyword_misses` exists: a low average can hide the errors that matter.

**What if** the hypothesis has more words than the reference? WER can be above 1.0 (above 100 percent). It is not a percentage of correct words; it is errors per reference word.
