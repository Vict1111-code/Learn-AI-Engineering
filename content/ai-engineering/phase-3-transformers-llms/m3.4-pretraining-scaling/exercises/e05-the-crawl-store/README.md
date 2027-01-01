# E05. The crawl store
**Scenario.** Before any cleaning, a pretraining team needs a place where crawled articles land. Your scraper visits Nigerian news sites every night (invented ones, in this exercise). The same article turns up under several addresses: with and without a trailing slash, with tracking tags such as `?utm_source=whatsapp`, with the host in capitals. Some pages are updated the next day. You build the small store that gives every article one stable ID, keeps only the newest version, and hands the last week of text to the cleaning step.

Only the Python standard library is needed. A record is a dict with the keys `url`, `date` (text such as `"2026-12-30"`), `headline` and `body`.

**Task.**

- `normalize_url(url)`: with `urllib.parse`: lowercase the scheme and the host, drop the fragment (`#...`), drop every query parameter whose name starts with `utm_`, sort the ones that remain by name, and remove a trailing `/` from the path unless the path is just `/`.
- `article_id(url)`: the first 16 hex characters of the SHA-256 of the normalized URL. Two addresses of the same article get the same ID.
- `add_article(store, record)`: `store` is a dict from ID to record. Raise `ValueError` if a key is missing or the body is empty after `strip()`. If the ID is new, add the record. If it exists, replace it only if the new record's date is **later**. Return `True` if the store changed, else `False`.
- `last_days(store, today, days=7)`: the records whose date is at most `days - 1` days before `today` and not after it, sorted by date and then by ID. Use `datetime.date.fromisoformat`.
- `training_text(records, separator="\n<|endoftext|>\n")`: for each record, the headline, an empty line and the body; all joined with `separator`. The separator tells the model where one document ends, so that it does not learn to continue a football report with a recipe.

**Why this is a piece of the project.** Your training plan starts with a data section: where the text comes from, how copies are removed and how much is left. This store is the first stage, and E03 is the next.

**What if** you used the URL itself as the key? One article reached through WhatsApp, Facebook and the front page would be three documents. Exact deduplication in E03 might catch it, unless one copy was updated. Stable IDs catch it at the door, and cheaply.

*Adapted from the 01 Edu project [NLP Scraper](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/nlp-scraper), rewritten for this course.*
