import asyncio


async def fetch_all(get_page, *, max_pages: int = 100) -> list:
    items, sent, cursor = [], set(), None
    for _ in range(max_pages):
        page = await get_page(cursor)
        batch = page.get("items") if isinstance(page, dict) else None
        if not isinstance(batch, list):
            raise ValueError("a page without an items list")
        items.extend(batch)
        sent.add(cursor)
        cursor = page.get("next")
        if cursor is None:
            return items
        if cursor in sent:
            raise RuntimeError(f"the server repeated the cursor {cursor!r}")
    raise RuntimeError(f"more than {max_pages} pages")
