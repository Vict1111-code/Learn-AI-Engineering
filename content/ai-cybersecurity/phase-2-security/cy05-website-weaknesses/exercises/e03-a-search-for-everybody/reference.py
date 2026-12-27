ORDERS = {
    "day": "day, id",
    "patient": "patient COLLATE NOCASE, id",
    "newest": "id DESC",
}
SIZE = 10


def page_number(page):
    """A whole number from 1 upwards. Everything else is page 1."""
    try:
        number = int(page)
    except (TypeError, ValueError):
        return 1
    return number if 1 <= number <= 1_000_000 else 1


def plain(words):
    """The signs % and _ mean something in LIKE. Here, they are ordinary letters."""
    return words.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def search(db, words, order="day", page=1):
    """One page of the bookings whose patient contains these words."""
    order_by = ORDERS.get(order, ORDERS["day"])             # our own text. No letter in it comes from outside
    return db.execute(
        rf"SELECT id, patient, day FROM bookings WHERE patient LIKE ? ESCAPE '\' ORDER BY {order_by} LIMIT ? OFFSET ?",
        (f"%{plain(words.strip())}%", SIZE, (page_number(page) - 1) * SIZE),
    ).fetchall()
