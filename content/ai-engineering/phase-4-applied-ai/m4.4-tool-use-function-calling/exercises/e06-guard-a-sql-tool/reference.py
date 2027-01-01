import re
import sqlite3

FORBIDDEN = {"insert", "update", "delete", "drop", "alter", "create", "attach", "pragma", "replace"}


def check_sql(sql, allowed_tables):
    q = sql.strip()
    if q.endswith(";"):
        q = q[:-1].rstrip()
    if ";" in q:
        raise ValueError("only one statement is allowed")
    if "--" in q or "/*" in q:
        raise ValueError("comments are not allowed")
    words = re.findall(r"[a-z_][a-z0-9_]*", q.lower())
    if not words or words[0] != "select":
        raise ValueError("only SELECT queries are allowed")
    bad = sorted(FORBIDDEN & set(words))
    if bad:
        raise ValueError(f"forbidden word: {bad[0]}")
    tables = re.findall(r"\b(?:from|join)\s+([a-z_][a-z0-9_]*)", q.lower())
    if not tables:
        raise ValueError("no table named")
    allowed = {t.lower() for t in allowed_tables}
    for t in tables:
        if t not in allowed:
            raise ValueError(f"table not allowed: {t}")
    return q


def add_limit(sql, max_rows):
    m = re.search(r"\blimit\s+(\d+)\s*$", sql, flags=re.IGNORECASE)
    if m:
        n = min(int(m.group(1)), max_rows)
        return sql[:m.start(1)] + str(n) + sql[m.end(1):]
    return f"{sql} LIMIT {max_rows}"


def run_read_query(conn, sql, allowed_tables, max_rows=50):
    try:
        q = add_limit(check_sql(sql, allowed_tables), max_rows)
    except ValueError as e:
        return {"error": f"refused: {e}"}
    try:
        cur = conn.execute(q)
        rows = [list(r) for r in cur.fetchall()]
    except sqlite3.Error as e:
        return {"error": f"query failed: {e}"}
    return {"columns": [d[0] for d in cur.description], "rows": rows, "truncated": len(rows) == max_rows, "sql": q}


def deliveries_for_customer(conn, customer_id, status=None, limit=20):
    q = "SELECT id, status, area FROM deliveries WHERE customer_id = ?"
    params = [customer_id]
    if status is not None:
        q += " AND status = ?"
        params.append(status)
    q += " ORDER BY id LIMIT ?"
    params.append(min(int(limit), 50))
    return [{"id": r[0], "status": r[1], "area": r[2]} for r in conn.execute(q, params).fetchall()]
