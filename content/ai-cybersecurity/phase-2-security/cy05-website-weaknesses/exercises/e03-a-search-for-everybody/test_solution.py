import sqlite3

import pytest
from solution import search

ROWS = [("Ada Obi", "2027-01-05"), ("bola Musa", "2027-01-04"), ("Mrs. O'Brien", "2027-01-04"), ('Chidi "CJ" Eze', "2027-01-03"),
        ("50% Discount Ltd", "2027-01-06"), ("under_score", "2027-01-02"), ("back\\slash", "2027-01-01"), ("Zara -- VIP", "2027-01-07"), ("Dr. Eze; Ward 3", "2027-01-08")]


@pytest.fixture
def db():
    c = sqlite3.connect(":memory:")
    c.execute("CREATE TABLE bookings (id INTEGER PRIMARY KEY, patient TEXT, day TEXT)")
    c.executemany("INSERT INTO bookings (patient, day) VALUES (?, ?)", ROWS)
    return c


def names(rows):
    return [r[1] for r in rows]


@pytest.mark.parametrize("name", [r[0] for r in ROWS])
def test_every_patient_can_be_found(db, name):
    assert names(search(db, name)) == [name]


@pytest.mark.parametrize("sign,name", [("'", "Mrs. O'Brien"), ("%", "50% Discount Ltd"), ("_", "under_score"), ("\\", "back\\slash"), ('"', 'Chidi "CJ" Eze'), (";", "Dr. Eze; Ward 3"), ("--", "Zara -- VIP")])
def test_every_sign_is_an_ordinary_sign(db, sign, name):
    assert names(search(db, sign)) == [name]


def test_parts_capitals_and_spaces(db):
    assert names(search(db, "  ADA ")) == ["Ada Obi"] and len(search(db, "")) == 9 == len(search(db, "   "))
    assert search(db, "nobody") == []


def test_orders(db):
    assert names(search(db, "", "day"))[:4] == ["back\\slash", "under_score", 'Chidi "CJ" Eze', "bola Musa"]
    assert names(search(db, "", "patient"))[:4] == ["50% Discount Ltd", "Ada Obi", "back\\slash", "bola Musa"]
    assert [r[0] for r in search(db, "", "newest")] == [9, 8, 7, 6, 5, 4, 3, 2, 1]


def test_the_same_day_is_sorted_by_id(db):
    rows = [r for r in search(db, "") if r[2] == "2027-01-04"]
    assert [r[0] for r in rows] == [2, 3]


@pytest.mark.parametrize("order", ["", "id", "DAY", "patient DESC", "length(patient)", "nonsense", None, "day, patient"])
def test_unknown_orders_mean_day(db, order):
    assert search(db, "", order) == search(db, "", "day")


def test_pages(db):
    db.executemany("INSERT INTO bookings (patient, day) VALUES (?, '2028-01-01')", [(f"P{n}",) for n in range(14)])       # 23 in total
    pages = [search(db, "", "newest", n) for n in (1, 2, 3, 4)]
    assert [len(p) for p in pages] == [10, 10, 3, 0]
    assert [r[0] for p in pages for r in p] == list(range(23, 0, -1))
    assert search(db, "", "newest", "2") == pages[1]


@pytest.mark.parametrize("page", [0, -1, "", "x", None, "1.5", "2; ", "9" * 30, []])
def test_strange_pages_mean_page_one(db, page):
    assert search(db, "", "day", page) == search(db, "", "day", 1)


def test_nothing_was_changed(db):
    for sign in ("'", "';", "\\'"):
        search(db, sign, sign, sign)
    assert db.execute("SELECT COUNT(*) FROM bookings").fetchone() == (9,)
