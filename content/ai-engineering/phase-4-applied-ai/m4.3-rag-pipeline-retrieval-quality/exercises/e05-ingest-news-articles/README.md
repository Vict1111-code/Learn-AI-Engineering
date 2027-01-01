# E05. Ingest a week of news without copies or stale pages

**Scenario.** A business newsroom in Nairobi wants an assistant that answers "What happened with the fuel price this week?" from its own articles. Its crawler saves raw items every hour, and the raw data is messy: the same article under three URLs (`http`, a trailing `/`, a `?utm_source=` tag), the same wire story copied by two desks, items with no body, items from last year and one dated next month. Lesson 2 says ingestion decides a surprising share of the final quality. You write the step that turns raw items into clean records with stable ids, and then into chunks that carry their headline and date.

Only the Python standard library is needed (`hashlib`, `datetime`, `urllib.parse`).

**Task.** A raw item is `{"url", "date", "headline", "body"}`, with `date` as `"YYYY-MM-DD"`.

- `normalize_url(url)`: lower-case the scheme and the host, use `https` for `http`, drop the query string and the fragment, and remove trailing `/` characters from the path (so a bare `/` becomes an empty path). So `HTTP://News.Example.com/fuel/?utm_source=x#top` becomes `https://news.example.com/fuel`.
- `article_id(url)`: the first 12 hex characters of the SHA-256 of the **normalised** URL. The same article always gets the same id, so a re-run updates it instead of adding a copy.
- `ingest(items, today, days=7)` returns `(records, skipped)`:
  - Look at the items in order. Skip an item, with a reason, in this order of checks:
    `"empty"` if the headline or the body is missing or only spaces;
    `"bad date"` if the date cannot be read with `date.fromisoformat`;
    `"future date"` if it is after `today`;
    `"too old"` if it is `days` or more days before `today` (so with `days=7`, today and the six days before are kept);
    `"duplicate url"` if an earlier kept item had the same normalised URL;
    `"duplicate body"` if an earlier kept item had the same body after lower-casing and collapsing all whitespace to single spaces.
  - A kept record is `{"id", "url", "date", "headline", "body"}` with the normalised URL and the stripped headline and body. `skipped` is a list of `(url as given, reason)`.
- `to_chunks(record, size, overlap)`: split the body's words into windows of `size` words, each starting `size - overlap` words after the previous one, stopping after the window that reaches the end. Each chunk is `{"id": f"{record_id}#{n}", "article_id", "date", "text"}` with `n` from 0 and `text` = `f"{headline} ({date})\n"` followed by the window's words joined with spaces. `overlap` must be at least 0 and smaller than `size`, otherwise raise `ValueError`.

**Why this is a piece of the project.** The project's policy assistant starts from documents that change. Stable ids, a date on every chunk and no copies are what let you re-run ingestion every night without the index growing and the answers repeating themselves.

**What if** you let the two copies of the wire story in? For "What happened with the fuel price?", both copies would be retrieved, fill two of the five passage slots with the same text, and push out the article that had the government's reply. Duplicates do not only waste storage; they crowd out the passages you need.

*Adapted from the 01 Edu subject [NLP Scraper, the scraper and storage step](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/nlp-scraper), rewritten for this course.*
