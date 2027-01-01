# E05. Sort tickets before the agent: clean the text, then route

**Scenario.** Half of the complaints at your shop arrive by email, with no category. Before the complaint investigator can count causes, each ticket needs one of the project's categories: `late`, `damaged`, `wrong_item` or `payment`. A model call for each of 5,000 tickets is slow and costs money, and most tickets are easy: "my parcel is 3 days late" needs no model. You write the cheap first step of a routing workflow: clean the text, count keyword matches per category, and send only the unclear tickets on (to a model, or to `"other"` for a person to read).

Only the Python standard library is needed.

**Task.** In `solution.py`:

- `STOP_WORDS`: a set that contains at least `{"a", "an", "the", "is", "was", "my", "i", "it", "to", "and", "of", "for", "me", "on", "in", "but", "not"}`. You may add more, but the tests only use these.
- `preprocess(text, stop_words=STOP_WORDS)`: return a list of tokens, in order:
  1. lowercase the text;
  2. turn every character that is not a letter `a` to `z`, a digit or whitespace into a space (so `"didn't"` becomes `"didn t"`);
  3. split on whitespace;
  4. drop every token that is in `stop_words`;
  5. stem each remaining token with one rule: try the endings `"ing"`, `"ed"`, `"es"`, `"s"` in that order, and remove the **first** one that the token ends with, but only if at least 3 characters are left. Remove at most one ending. (`"refunds"` → `"refund"`, `"delayed"` → `"delay"`, `"boxes"` → `"box"`, `"bus"` stays `"bus"`.)
- `route(text, keywords, min_score=1, margin=1)`: `keywords` maps a category to a list of words. Run each word through `preprocess` too (with the same stop words), so that `"refunds"` in the list and `"refund"` in a ticket match. A category's score is the number of **distinct** tokens of the ticket that are among its keyword stems. Return a dict:
  - `"category"`: the category with the highest score, or `"other"` when the best score is below `min_score`, or when the best score minus the second best is below `margin` (a tie, or too close to call). With a single category, the second best is 0.
  - `"scores"`: a dict of every category's score;
  - `"tokens"`: the ticket's tokens from `preprocess`.

**Why this is a piece of the project.** In the project, `count_tickets(by="category")` already knows the categories. Real tickets do not. This is the routing workflow of lesson 1 with the cheapest classifier there is, and `"other"` is where a model call (or a person) takes over. The agent then works on counts you can trust.

**What if** a ticket says "the box was damaged and it came late"? Both `late` and `damaged` score 1, the margin is 0, and the router says `"other"`. That is the right answer for a cheap rule: it does not know which one the customer cares about, so it does not pretend.

**What if** you skipped the stemming? "delayed", "delays" and "delay" would be three different words, and you would need every form in your keyword list. Stemming is crude (it turns "charges" into "charg"), but because the keywords go through the same function, the two sides still meet.

*Adapted from the 01 Edu subject [NLP, exercise 6 (text preprocessing)](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/00-Piscines/piscine-ai/quest-05-nlp-and-computer-vision/nlp), rewritten for this course.*
