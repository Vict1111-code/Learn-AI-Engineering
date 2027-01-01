---
id: c05
title: Multi-tenancy and isolation
minutes: 50
---

## In plain words

Think of a block of flats: one building, many families. They share the walls, the water and the gate, but every flat has its own lock, and the caretaker never gives one family's keys or letters to another family. One family's party should not cut off the water for everybody else. The one thing to remember: many customers can share one service, but every place that holds their things must keep them apart, every time.

## Concept

A **tenant** is a customer organisation that uses your service: a shop, a school, a law firm. A **multi-tenant** service serves many of them from one deployment. It is cheaper to run than one copy per customer, but it carries one promise above all others: **one tenant never sees another tenant's data**. Break that once and you may lose the customer, and in many industries you have a reportable incident.

AI services make the promise harder to keep, because data flows through more places than in a normal app: the database, the vector index, the answer cache, the traces, the eval datasets, fine-tuning data, and the model's context window. A leak can happen in any of them.

There are three common layouts:

| Layout | How | Good for | Cost |
|---|---|---|---|
| **Shared tables** (pool) | One set of tables, a `tenant_id` on every row | Many small tenants | Isolation depends on every query being right |
| **Schema per tenant** | One Postgres schema per tenant | Tens to hundreds of tenants | Migrations run once per schema |
| **Database per tenant** (silo) | Separate database, sometimes separate servers | A few large or regulated customers | Most expensive to run and change |

Many products mix them: shared tables for most customers, a silo for the bank that requires one.

## Deep dive

**One scoped path to the data.** In a shared-table design, the main risk is the one query that forgot `WHERE tenant_id = ?`. Reduce the number of places that can forget: write one helper (or a repository class) that takes the caller's tenant and user and is the only way to load conversations, messages and documents. Code review then has one function to check instead of forty queries.

**Where the tenant comes from.** Take the tenant from the authenticated identity (the API key or the login token), never from the request body or a query parameter the client controls. A request that says `{"tenant": "lumen"}` while authenticated as Kora is either a bug or an attack.

**`404`, not `403`.** When someone asks for a conversation that belongs to another tenant, answer as if it does not exist. A `403 Forbidden` confirms that the id is real, which tells an attacker their guess was right.

**A second wall: Postgres row-level security (RLS).** With RLS, the database itself adds the tenant condition to every query on a table, so a query that forgot it returns only the caller's rows (or nothing) instead of everyone's. The pattern:

```sql
ALTER TABLE messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE messages FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON messages
  USING (tenant_id = current_setting('app.tenant_id'))
  WITH CHECK (tenant_id = current_setting('app.tenant_id'));
```

and at the start of each transaction the service runs `SET LOCAL app.tenant_id = 'kora'`. `USING` filters what can be read; `WITH CHECK` stops rows being written with another tenant's id. Three details from the Postgres documentation matter in practice. Once RLS is enabled with no policy, nothing is visible: the default is deny. The table's **owner** normally bypasses RLS, which is why `FORCE ROW LEVEL SECURITY` is there, and why the service should connect as a role that does not own the tables. **Superusers** and roles with `BYPASSRLS` always bypass it, so never run the service as one. And use `SET LOCAL` (which ends with the transaction) rather than `SET`, because pooled connections are reused by other requests, and a setting left behind on a connection is exactly the leak you were trying to prevent.

**Every other store needs the same care.** Vector search must filter by tenant before ranking (lesson 3 and exercise 2). Cache keys include the tenant (lesson 4). Traces and logs carry a hashed tenant id so you can find and delete one tenant's data. Eval datasets built from production (Module 5.1) stay per tenant unless the customer agreed otherwise. If you fine-tune on customer data, one tenant's data must not train a model that serves another unless your contract says so.

**Noisy neighbours.** Isolation is also about capacity. One tenant running a bulk import can slow everyone. Per-tenant rate limits and per-tenant quotas on model spend keep one customer's burst from becoming everyone's outage.

**Test the promise.** Write tests that act as tenant A and try to reach tenant B's data through every endpoint, by id, by search, by feedback on B's message, with an idempotency key B used. Run them in CI on every change. The project's `api_check.py` does this; the module's verifier removes the tenant filter from the reference solution and checks that those tests fail.

## Technical example

A single scoped loader, and a test that tries every cross-tenant read:

```python
RECORDS = {
    "c1": {"tenant": "kora", "user": "ada", "text": "Kettle refund"},
    "c2": {"tenant": "kora", "user": "tobi", "text": "Delivery to Lekki"},
    "c3": {"tenant": "lumen", "user": "zara", "text": "Bulb guarantee"},
}

def load(record_id, tenant, user):
    r = RECORDS.get(record_id)
    if r is None or r["tenant"] != tenant or r["user"] != user:
        return 404, None
    return 200, r["text"]

callers = [("kora", "ada"), ("kora", "tobi"), ("lumen", "zara")]
leaks = 0
for tenant, user in callers:
    for rid, r in RECORDS.items():
        status, _ = load(rid, tenant, user)
        mine = r["tenant"] == tenant and r["user"] == user
        if status == 200 and not mine:
            leaks += 1
        print(f"{tenant}/{user} -> {rid}: {status}")
print("leaks:", leaks)
```

It prints:

```text
kora/ada -> c1: 200
kora/ada -> c2: 404
kora/ada -> c3: 404
kora/tobi -> c1: 404
kora/tobi -> c2: 200
kora/tobi -> c3: 404
lumen/zara -> c1: 404
lumen/zara -> c2: 404
lumen/zara -> c3: 200
leaks: 0
```

Every caller reads exactly one record: their own. Nine attempts, three successes, zero leaks. Delete the tenant check from `load` and the same test counts the leak at once.

## Real-life scenario

An HR software company added an AI assistant that answered questions about company policies. Each customer uploaded its handbook. The vector search filtered by tenant, but the answer cache was keyed on the question alone. Two customers' employees asked "how many days of annual leave do I get?" within an hour; the second got the first company's answer, with that company's name in it. The leak was found when the employee asked HR about it. The fix was the tenant in the cache key, a sweep of every other shared store for the same mistake, and cross-tenant tests that covered the cache as well as the database.

**What if** their cross-tenant tests had covered every store, not just the database? The cache bug would have failed a test before release.

## Common mistakes

- Taking the tenant from the request body instead of the authenticated identity.
- Forty queries that each add their own tenant filter, and one that does not.
- Answering `403` for another tenant's resource.
- Enabling RLS but running the service as the table owner or a superuser.
- `SET` instead of `SET LOCAL` with a connection pool.
- Isolating the database but not the vector index, cache, traces or eval sets.
- No cross-tenant tests, or tests that only cover the happy path.

## Check yourself

1. Which layout would you pick for 2,000 small shops and one bank, and why?
2. Why return `404` rather than `403` for another tenant's conversation?
3. What do `USING` and `WITH CHECK` each do in an RLS policy?
4. List four places outside the main database where tenant data can leak in an AI service.
