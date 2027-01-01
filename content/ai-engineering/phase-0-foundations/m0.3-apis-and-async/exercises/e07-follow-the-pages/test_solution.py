import asyncio

import pytest
from solution import fetch_all


def server(pages):
    """pages: cursor -> (items, next). Records the cursors it was asked for."""
    asked = []

    async def get_page(cursor):
        asked.append(cursor)
        await asyncio.sleep(0)
        items, nxt = pages[cursor]
        return {"items": items, "next": nxt}

    return get_page, asked


def test_three_pages_in_order():
    get_page, asked = server({None: ([1, 2], "p2"), "p2": ([3, 4], "p3"), "p3": ([5], None)})
    assert asyncio.run(fetch_all(get_page)) == [1, 2, 3, 4, 5]
    assert asked == [None, "p2", "p3"]


def test_one_page_and_empty_pages():
    get_page, _ = server({None: ([], None)})
    assert asyncio.run(fetch_all(get_page)) == []
    get_page, _ = server({None: ([], "b"), "b": (["x"], None)})
    assert asyncio.run(fetch_all(get_page)) == ["x"]


def test_a_repeated_cursor_stops_the_loop():
    get_page, asked = server({None: ([1], "a"), "a": ([2], "b"), "b": ([3], "a")})
    with pytest.raises(RuntimeError):
        asyncio.run(fetch_all(get_page))
    assert len(asked) == 3


def test_too_many_pages():
    pages = {None: ([0], "c1")}
    pages.update({f"c{i}": ([i], f"c{i + 1}") for i in range(1, 10)})
    get_page, asked = server(pages)
    with pytest.raises(RuntimeError):
        asyncio.run(fetch_all(get_page, max_pages=5))
    assert len(asked) == 5
    get_page, _ = server({None: ([1], "x"), "x": ([2], None)})
    assert asyncio.run(fetch_all(get_page, max_pages=2)) == [1, 2]


def test_a_page_without_items():
    async def get_page(cursor):
        return {"next": None}
    with pytest.raises(ValueError):
        asyncio.run(fetch_all(get_page))

    async def get_text(cursor):
        return {"items": "abc", "next": None}
    with pytest.raises(ValueError):
        asyncio.run(fetch_all(get_text))


def test_server_errors_propagate():
    async def get_page(cursor):
        if cursor == "p2":
            raise ConnectionError("reset by peer")
        return {"items": [1], "next": "p2"}
    with pytest.raises(ConnectionError):
        asyncio.run(fetch_all(get_page))
