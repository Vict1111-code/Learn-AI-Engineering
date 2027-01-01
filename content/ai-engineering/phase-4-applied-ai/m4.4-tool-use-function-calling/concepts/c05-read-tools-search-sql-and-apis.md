---
id: c05
title: "Read tools in practice: search, SQL and outside APIs"
minutes: 55
---

## In plain words

Most tools only look things up, like a receptionist who checks the appointment book. Even looking up can go wrong: reading the wrong person's page, reading out the whole book when one line was asked for, or waiting forever for a phone call to another office. A good receptionist looks up only the caller's own booking, reads out just what matters, in a form the caller understands, and says "the line is down, try later" instead of hanging on. **Remember: a read tool returns the right person's data, only what is needed, quickly and honestly.**

## Concept

Most useful tools only **read**: search the help centre, look up a customer's orders, fetch exchange rates, check stock. Read tools are where tool calling pays for itself, because they give the model fresh, specific facts at the moment it needs them. They are also where many quiet failures happen: the wrong customer's data, a query that returns everything, a slow outside API that freezes every chat, or a result so large that it pushes the real question out of the model's attention.

This lesson covers the three read tools you will build most often, and the habits that keep them correct, fast and safe.

## Deep dive

**Search as a tool.** Your Module 4.2 and 4.3 retrieval becomes a tool: `search_help_articles(query, top_k=5)`. The difference from fixed RAG is that the model decides **when** to search and **what** to search for, and can search again with a better query. That helps for multi-step questions and hurts when the model searches for things it should not, or never searches at all. Keep both options: fixed retrieval for simple question answering, a search tool for assistants that do several things. Return passages with ids and titles, so the model can cite them as in Module 4.3.

**Database lookups.** Two designs:

- **Specific query tools** (`list_orders(customer_id, status, limit)`): you write the SQL, with parameters, once; the model fills in values. Safe, fast, predictable. Prefer this.
- **Text-to-SQL** (the model writes SQL): flexible and risky. If you must, do all of these: run it as a database user with **read-only** rights on a limited set of views; enforce row-level security so a user only sees their own rows; add a `LIMIT` and a statement timeout; allow only `SELECT`; show the model the schema of the allowed views with descriptions of each column; and log every query. Never concatenate model text into SQL that runs with your application's normal rights.

Always use **parameterised queries** in your own tool code (`cursor.execute("... WHERE id = ?", (order_id,))`), never string formatting: a value from the model is user input, and SQL injection works through models too.

**Outside APIs.** Weather, exchange rates, shipping, payments in read mode. Treat them like any network call (Module 0.3 and 4.1): a timeout on every call, retries with backoff for reads, caching for data that changes slowly (an exchange rate cached for 10 minutes), and a fallback message when the service is down. Keep API keys in your server, never in the prompt. Remember that what the API returns is untrusted text too (lesson 3).

**Fit the result to the question.** Return only the fields the model needs, sorted usefully, with a count and a note when the list was cut. Convert raw values into forms the model will not misread: amounts with currency and units, dates in the user's time zone. A model that gets `"amount": 1250000` from an API that counts in kobo will happily tell a customer they owe ₦1,250,000 instead of ₦12,500.

**Freshness and honesty.** A tool result reflects one moment. Include the time it was fetched when it matters ("as of 14:05"), and let the model say so. If the data might be stale (a cache, a nightly copy), say that too.

## Technical example

A safe lookup tool with a parameterised query, the user id from the session, a limit, and units made explicit. It uses SQLite in memory, so it runs anywhere:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders (id TEXT, customer TEXT, status TEXT, amount_kobo INTEGER, placed TEXT)")
db.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", [
    ("ORD-554433", "C1042", "out for delivery", 1_250_000, "2026-12-20"),
    ("ORD-120934", "C1042", "delivered", 480_000, "2026-12-02"),
    ("ORD-777001", "C2001", "delivered", 99_000, "2026-12-21"),
])

def list_orders(session_user, status=None, limit=5):
    sql = "SELECT id, status, amount_kobo, placed FROM orders WHERE customer = ?"
    params = [session_user]
    if status:
        sql += " AND status = ?"
        params.append(status)
    sql += " ORDER BY placed DESC LIMIT ?"
    params.append(min(int(limit), 20))
    rows = db.execute(sql, params).fetchall()
    return [{"order_id": r[0], "status": r[1], "amount": f"₦{r[2] / 100:,.2f}", "placed": r[3]} for r in rows]

for order in list_orders("C1042"):
    print(order)
print(list_orders("C1042", status="x' OR '1'='1"))
```

It prints:

```text
{'order_id': 'ORD-554433', 'status': 'out for delivery', 'amount': '₦12,500.00', 'placed': '2026-12-20'}
{'order_id': 'ORD-120934', 'status': 'delivered', 'amount': '₦4,800.00', 'placed': '2026-12-02'}
[]
```

Customer C2001's order never appears, because the customer id comes from the session. The injection attempt in `status` is just a strange status value to a parameterised query, so it matches nothing. And the amount reaches the model in naira, not as a bare number of kobo.

## Real-life scenario

A ride-hailing company in Accra lets its support assistant write SQL against a copy of the production database, "read-only, so it is safe". The database user can read every table. A driver asks the assistant about their earnings and, through a cleverly worded question, gets it to run a query that lists other drivers' phone numbers and earnings. Nothing was written, yet a serious data leak happened.

What if the assistant had used specific query tools taking the driver id from the session, or, at the very least, a database user restricted to views filtered by row-level security? Read-only protects your data from being changed. It does nothing to stop it from being **read by the wrong person**.

## Common mistakes

- Text-to-SQL running with broad read rights, assuming read-only means safe.
- Building SQL with string formatting from model arguments.
- Taking the customer or driver id from the model instead of the session.
- No timeout or cache on outside APIs, so one slow service freezes every chat.
- Returning raw units (kobo, cents, UTC timestamps) that the model then misreads.
- Large unsorted results with no count or note that they were cut.

## Check yourself

1. When would you give the model a search tool instead of fixed retrieval?
2. List four safeguards needed if you allow text-to-SQL at all.
3. What if an API returns amounts in kobo? What should your tool return to the model?
4. Why does "read-only" not prevent a data leak?
