def search(db, words, order="day", page=1):
    """One page of the bookings whose patient contains these words."""
    start = (int(page) - 1) * 10
    return db.execute(
        f"SELECT id, patient, day FROM bookings WHERE patient LIKE '%{words}%' ORDER BY {order} LIMIT 10 OFFSET {start}"
    ).fetchall()
