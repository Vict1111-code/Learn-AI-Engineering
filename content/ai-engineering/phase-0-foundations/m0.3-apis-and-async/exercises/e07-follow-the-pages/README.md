# E07. Follow the pages, and never forever

**Scenario.** A school's results API returns students 50 at a time. Each answer has the students of that page and a `next` cursor: a short text that you send back to get the following page. When `next` is `None`, there are no more pages. Last term a bug on the server sent the same cursor back again and again, and the old client looped all night.

**Task.** In `solution.py` write `async def fetch_all(get_page, *, max_pages=100) -> list`.

- `get_page` is an async function: `await get_page(cursor)` returns a dict `{"items": [...], "next": "abc" or None}`. The first call is `get_page(None)`.
- Keep asking with each page's `next`, and return every item of every page, in order, in one list.
- The pages come one after another: you cannot ask for page 3 before page 2 gave you its cursor.
- If a `next` cursor repeats one you have already sent, raise `RuntimeError` (the server is going round in circles). If more than `max_pages` pages would be needed, raise `RuntimeError` too.
- If a page has no `items` list (missing, or not a list), raise `ValueError`. An empty list is fine.
- Errors raised by `get_page` itself propagate unchanged.

**Why this is a piece of the project.** Most real APIs page their lists, and the project's `fetch_many` will call it. The guard against a loop is the same idea as the total deadline: every loop that waits on a network needs a way to stop.

**What if** you used `asyncio.gather` to fetch all the pages at once? You cannot: you do not know the cursor of page 2 until page 1 has arrived. Cursor paging is sequential by nature. Concurrency helps when you fetch many **different** lists, one cursor chain each.

**What if** the server adds a student while you are on page 3? With cursors, a good API still gives each student once. With page numbers (`?page=4`), the list can shift under you and one student appears twice or not at all. That is why many APIs moved to cursors.
