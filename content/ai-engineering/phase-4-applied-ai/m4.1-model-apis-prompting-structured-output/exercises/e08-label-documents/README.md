# E08. Label documents with a model, and trust only what passes

**Scenario.** A law firm in Lagos receives a few hundred documents a day: letters, invoices, court notices, contracts, some in English and some in French. It wants each one sorted into a category and given a few tags, so the right person sees it first. Instead of training a classifier, the firm asks a model for a small JSON label. The model is good, but not perfect: sometimes it invents a category, writes ten tags, or returns a confidence of `"high"`. Your code decides what counts as a label, asks once for a repair, and sends the rest to a person. Then it gives the office manager a short report.

Only the Python standard library is needed (no Pydantic this time: you write the checks by hand, so you see exactly what a schema does). The tests give you a fake model: a plain Python function that returns recorded replies.

**Task.**

- `parse_label(text, categories)` reads one reply and returns `{"category", "tags", "language", "confidence"}`, or raises `ValueError` whose message lists **every** problem found, one per line, each line starting with the field name and a colon (for example `category: "gossip" is not allowed`).
  - Take the text from the first `{` to the last `}` and parse it with `json.loads`. No `{`, invalid JSON or not an object: raise `ValueError` starting with `json:`.
  - `category`: a string equal to one of `categories` when both are lower-cased. Return it spelled as in `categories`.
  - `tags`: a list of strings. Clean each tag: strip, lower-case, spaces inside become `-`. Drop empty tags and repeated tags (keep the first). More than 5 tags **after** cleaning is a problem (`tags: ...`).
  - `language`: exactly two lower-case letters, such as `"en"` or `"fr"`.
  - `confidence`: an `int` or `float` (not `bool`) from 0 to 1.
  - A missing field is a problem for that field.
- `label_document(text, model, categories, max_repairs=1)`:
  - Send `model` the messages `[{"role": "system", "content": ...}, {"role": "user", "content": text}]`. The system message must name every category. `model(messages)` returns the reply text.
  - If `parse_label` fails, add the reply as an assistant message, then a user message starting with `Your last reply was not valid.` followed by the error text, and call again, at most `max_repairs` times.
  - Return the label plus `"calls"` (how many times the model was called). If it still fails, return `{"category": "needs review", "tags": [], "language": None, "confidence": 0.0, "calls": n}`.
- `label_report(labels)` returns `{"by_category": {...}, "by_language": {...}, "needs_review": n, "top_tags": [(tag, count), ...]}`: counts per category and per language (leave out `None`), the number of `"needs review"`, and the three most used tags, most used first, ties in alphabetical order.

**Why this is a piece of the project.** This is Part C of the project in miniature: a structured answer, business rules a schema cannot say alone ("at most 5 tags after cleaning"), one repair, and an honest count of calls. In the project you do the same with Pydantic and a real provider.

**What if** you dropped invalid labels silently instead of sending them to "needs review"? A court notice with an invented category would sit in nobody's queue until its deadline passed. A label you cannot trust must land in front of a person, and the report must show how many did.

*Adapted from the 01 Edu subject [Document Categorization, the tagging system](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/00-Piscines/piscine-ai/quest-05-nlp-and-computer-vision/document-categorization), rewritten for this course.*
