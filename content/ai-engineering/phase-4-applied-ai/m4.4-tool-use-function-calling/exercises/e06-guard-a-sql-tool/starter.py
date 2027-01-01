import re
import sqlite3


def check_sql(sql, allowed_tables):
    return sql


def add_limit(sql, max_rows):
    return sql


def run_read_query(conn, sql, allowed_tables, max_rows=50):
    cur = conn.execute(sql)
    return {"columns": [d[0] for d in cur.description], "rows": [list(r) for r in cur.fetchall()], "truncated": False, "sql": sql}


def deliveries_for_customer(conn, customer_id, status=None, limit=20):
    rows = conn.execute(f"SELECT id, status, area FROM deliveries WHERE customer_id = '{customer_id}' ORDER BY id").fetchall()
    return [{"id": r[0], "status": r[1], "area": r[2]} for r in rows]
