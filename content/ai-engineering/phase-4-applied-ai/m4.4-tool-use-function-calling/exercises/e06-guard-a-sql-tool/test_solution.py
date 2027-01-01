import sqlite3

import pytest
from solution import add_limit, check_sql, deliveries_for_customer, run_read_query

ALLOWED = {"deliveries", "areas"}


def db():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE deliveries (id INTEGER, customer_id TEXT, status TEXT, area TEXT)")
    conn.execute("CREATE TABLE areas (name TEXT, zone TEXT)")
    conn.execute("CREATE TABLE staff (name TEXT, salary INTEGER)")
    rows = [(i, f"C{i % 3}", "failed" if i % 4 == 0 else "delivered", ["Wuse", "Garki", "Maitama"][i % 3]) for i in range(1, 101)]
    conn.executemany("INSERT INTO deliveries VALUES (?, ?, ?, ?)", rows)
    conn.executemany("INSERT INTO areas VALUES (?, ?)", [("Wuse", "A"), ("Garki", "B"), ("Maitama", "A")])
    conn.execute("INSERT INTO staff VALUES ('Ada', 900000)")
    return conn


def test_check_sql_accepts_a_plain_select():
    assert check_sql("  SELECT area, COUNT(*) FROM deliveries GROUP BY area;  ", ALLOWED) == \
        "SELECT area, COUNT(*) FROM deliveries GROUP BY area"
    assert check_sql("select d.id from deliveries d join areas a on a.name = d.area", ALLOWED)


@pytest.mark.parametrize("sql, reason", [
    ("SELECT 1; DROP TABLE deliveries", "one statement"),
    ("SELECT * FROM deliveries -- and more", "comments"),
    ("DELETE FROM deliveries", "only SELECT"),
    ("SELECT * FROM deliveries UNION SELECT name, salary, 1, 1 FROM staff", "table not allowed: staff"),
    ("select replace(area, 'W', 'V') from deliveries", "forbidden word: replace"),
    ("SELECT 1", "no table"),
])
def test_check_sql_refuses(sql, reason):
    with pytest.raises(ValueError) as e:
        check_sql(sql, ALLOWED)
    assert reason in str(e.value)


def test_add_limit():
    assert add_limit("SELECT * FROM deliveries", 50) == "SELECT * FROM deliveries LIMIT 50"
    assert add_limit("SELECT * FROM deliveries limit 1000", 50) == "SELECT * FROM deliveries limit 50"
    assert add_limit("SELECT * FROM deliveries LIMIT 5", 50) == "SELECT * FROM deliveries LIMIT 5"


def test_run_read_query():
    conn = db()
    out = run_read_query(conn, "SELECT area, COUNT(*) AS n FROM deliveries WHERE status = 'failed' GROUP BY area ORDER BY area", ALLOWED)
    assert out["columns"] == ["area", "n"] and out["rows"] == [["Garki", 9], ["Maitama", 8], ["Wuse", 8]]
    assert out["truncated"] is False and out["sql"].endswith("LIMIT 50")
    big = run_read_query(conn, "SELECT id FROM deliveries", ALLOWED, max_rows=10)
    assert len(big["rows"]) == 10 and big["truncated"] is True


def test_refused_queries_never_run():
    conn = db()
    out = run_read_query(conn, "SELECT * FROM deliveries; DELETE FROM deliveries", ALLOWED)
    assert out["error"].startswith("refused:")
    assert conn.execute("SELECT COUNT(*) FROM deliveries").fetchone()[0] == 100
    assert run_read_query(conn, "SELECT nope FROM deliveries", ALLOWED)["error"].startswith("query failed:")


def test_the_safe_tool():
    conn = db()
    rows = deliveries_for_customer(conn, "C1", status="failed")
    assert rows[0] == {"id": 4, "status": "failed", "area": "Garki"} and all(r["status"] == "failed" for r in rows)
    assert len(deliveries_for_customer(conn, "C1", limit=500)) == 34
    assert len(deliveries_for_customer(conn, "C1", limit=3)) == 3
    assert deliveries_for_customer(conn, "C1' OR '1'='1") == []
