# E06. Guard a read-only SQL tool

**Scenario.** A logistics company in Abuja lets its internal analytics assistant answer questions like "How many deliveries failed in Wuse last week?" by writing SQL. Lesson 5 is clear that text-to-SQL is risky: the model can write a query that changes data, reads tables it should not, or returns 80,000 rows into the prompt. The real protection is a read-only database user on limited views. Your code adds a second wall in front of it: it checks every query, forces a row limit, and reports problems as tool errors the model can fix. For customer-facing questions you also write the safer kind of tool, one query written by you with parameters, where the model only fills in values.

Only the Python standard library is needed (`sqlite3`, `re`). The tests build a small in-memory database.

**Task.**

- `check_sql(sql, allowed_tables)` returns the cleaned query or raises `ValueError` with a short reason:
  1. Strip spaces and **one** trailing `;`. Any other `;` means more than one statement: refuse.
  2. Refuse comments (`--` or `/*`): they are a common way to hide the rest of a query.
  3. The query must start with the word `select` (any case).
  4. Refuse these whole words anywhere, in any case: `insert`, `update`, `delete`, `drop`, `alter`, `create`, `attach`, `pragma`, `replace`.
  5. Every table named after `from` or `join` must be in `allowed_tables` (compare in lower case), and there must be at least one.
- `add_limit(sql, max_rows)`: if the query ends with `limit N` (any case), replace `N` with `min(N, max_rows)`; otherwise append ` LIMIT max_rows`.
- `run_read_query(conn, sql, allowed_tables, max_rows=50)` returns a dict for the model:
  - on success `{"columns": [...], "rows": [[...], ...], "truncated": bool, "sql": the query that ran}`, where `truncated` is true when exactly `max_rows` rows came back (there may be more);
  - if `check_sql` refuses, `{"error": "refused: " + reason}`, and the query never reaches the database;
  - if SQLite raises an error, `{"error": "query failed: " + message}`.
- `deliveries_for_customer(conn, customer_id, status=None, limit=20)`: the safe tool. Use **placeholders** (`?`) for every value, never string formatting. Return the rows of `deliveries` for that customer (and that status, if given) as dicts with `id`, `status` and `area`, ordered by `id`, at most `min(limit, 50)` rows.

**Why this is a piece of the project.** The project's read tools must be "useful and provably safe". The tests of this exercise are the kind of proof the rubric asks for: a dangerous query that is refused before it runs, and an injection attempt that returns nothing.

**What if** `deliveries_for_customer` built its query with an f-string? A "customer id" of `C1' OR '1'='1` would return every customer's deliveries, names and addresses included, to whoever was chatting. With placeholders it is just a strange id that matches nobody. A keyword filter like `check_sql` is a second wall, never the only one: the database user's own rights are the first.
