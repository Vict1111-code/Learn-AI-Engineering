import hashlib
from datetime import date

import pytest
from solution import article_id, ingest, normalize_url, to_chunks

TODAY = date(2027, 1, 8)


def item(url, day="2027-01-07", headline="Fuel price rises", body="The pump price rose by 12 shillings on Monday."):
    return {"url": url, "date": day, "headline": headline, "body": body}


def test_normalize_url():
    assert normalize_url("HTTP://News.Example.com/fuel/?utm_source=x#top") == "https://news.example.com/fuel"
    assert normalize_url("https://news.example.com/") == "https://news.example.com"
    assert normalize_url("https://news.example.com/Fuel") == "https://news.example.com/Fuel"


def test_article_id_is_stable():
    a = article_id("http://news.example.com/fuel/")
    assert a == hashlib.sha256(b"https://news.example.com/fuel").hexdigest()[:12]
    assert a == article_id("https://NEWS.example.com/fuel?ref=home")


def test_ingest_skips_with_reasons_in_order():
    items = [
        item("https://news.example.com/fuel"),
        item("http://news.example.com/fuel/?utm_source=tw"),
        item("https://news.example.com/wire-copy", body="  the pump PRICE rose by 12 shillings\non Monday. "),
        item("https://news.example.com/empty", body="   "),
        item("https://news.example.com/bad", day="07/01/2027"),
        item("https://news.example.com/next-month", day="2027-02-01"),
        item("https://news.example.com/old", day="2027-01-01"),
        item("https://news.example.com/edge", day="2027-01-02", body="Six days ago still counts."),
    ]
    records, skipped = ingest(items, TODAY)
    assert [r["url"] for r in records] == ["https://news.example.com/fuel", "https://news.example.com/edge"]
    assert skipped == [
        ("http://news.example.com/fuel/?utm_source=tw", "duplicate url"),
        ("https://news.example.com/wire-copy", "duplicate body"),
        ("https://news.example.com/empty", "empty"),
        ("https://news.example.com/bad", "bad date"),
        ("https://news.example.com/next-month", "future date"),
        ("https://news.example.com/old", "too old"),
    ]


def test_records_are_clean():
    records, _ = ingest([item("https://news.example.com/x", headline="  Fuel  ", body=" Text here. ")], TODAY)
    assert records == [{"id": article_id("https://news.example.com/x"), "url": "https://news.example.com/x",
                        "date": "2027-01-07", "headline": "Fuel", "body": "Text here."}]
    assert ingest([], TODAY) == ([], [])
    assert ingest([{"url": "https://a.example.com/1", "date": "2027-01-07", "body": "x"}], TODAY)[1] == [("https://a.example.com/1", "empty")]


def test_to_chunks_carry_headline_and_date():
    rec = {"id": "abc", "date": "2027-01-07", "headline": "Fuel price rises", "body": " ".join(f"w{i}" for i in range(10))}
    chunks = to_chunks(rec, 4, 1)
    assert [c["id"] for c in chunks] == ["abc#0", "abc#1", "abc#2"]
    assert chunks[0]["text"] == "Fuel price rises (2027-01-07)\nw0 w1 w2 w3"
    assert chunks[1]["text"].endswith("w3 w4 w5 w6") and chunks[2]["text"].endswith("w6 w7 w8 w9")
    assert all(c["article_id"] == "abc" and c["date"] == "2027-01-07" for c in chunks)


def test_to_chunks_edges():
    rec = {"id": "abc", "date": "2027-01-07", "headline": "H", "body": "one two"}
    assert len(to_chunks(rec, 5, 2)) == 1
    with pytest.raises(ValueError):
        to_chunks(rec, 3, 3)
    with pytest.raises(ValueError):
        to_chunks(rec, 3, -1)
