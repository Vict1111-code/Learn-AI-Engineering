import pytest
from solution import add_article, article_id, last_days, normalize_url, training_text


def rec(url, date, headline="Fuel price falls", body="Prices fell in Abuja today."):
    return {"url": url, "date": date, "headline": headline, "body": body}


def test_normalize_url():
    assert normalize_url("HTTPS://News.Example.NG/business/fuel/?utm_source=whatsapp&b=2&a=1#top") == \
        "https://news.example.ng/business/fuel?a=1&b=2"
    assert normalize_url("https://news.example.ng/") == "https://news.example.ng/"
    assert normalize_url("https://news.example.ng/sport?page=2") == "https://news.example.ng/sport?page=2"


def test_same_article_same_id():
    a = article_id("https://news.example.ng/business/fuel")
    assert a == article_id("https://NEWS.example.ng/business/fuel/?utm_medium=social")
    assert a != article_id("https://news.example.ng/business/fuel?page=2")
    assert len(a) == 16 and all(c in "0123456789abcdef" for c in a)


def test_add_keeps_the_newest():
    store = {}
    assert add_article(store, rec("https://news.example.ng/a", "2026-12-28"))
    assert not add_article(store, rec("https://news.example.ng/a/?utm_source=x", "2026-12-28", body="Copy."))
    assert add_article(store, rec("https://news.example.ng/a", "2026-12-29", body="Updated."))
    assert not add_article(store, rec("https://news.example.ng/a", "2026-12-27", body="Old."))
    assert len(store) == 1 and list(store.values())[0]["body"] == "Updated."


def test_bad_records():
    with pytest.raises(ValueError):
        add_article({}, {"url": "https://x.example.ng/", "date": "2026-12-30", "headline": "Hi"})
    with pytest.raises(ValueError):
        add_article({}, rec("https://x.example.ng/", "2026-12-30", body="   "))


def test_last_days():
    store = {}
    for i, date in enumerate(["2026-12-24", "2026-12-25", "2026-12-31", "2027-01-02", "2026-12-31"]):
        add_article(store, rec(f"https://news.example.ng/{i}", date, headline=str(i)))
    week = last_days(store, "2026-12-31")
    assert [r["date"] for r in week] == ["2026-12-25", "2026-12-31", "2026-12-31"]
    assert sorted(r["headline"] for r in week[1:]) == ["2", "4"]
    assert [r["headline"] for r in last_days(store, "2026-12-31", days=1)] == sorted(["2", "4"], key=lambda h: article_id(f"https://news.example.ng/{h}"))
    assert last_days({}, "2026-12-31") == []


def test_training_text():
    text = training_text([rec("u1", "d", "One", "First body."), rec("u2", "d", "Two", "Second body.")])
    assert text == "One\n\nFirst body.\n<|endoftext|>\nTwo\n\nSecond body."
    assert training_text([]) == ""
