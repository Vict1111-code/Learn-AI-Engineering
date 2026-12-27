# Project: Kora Assist API, a Multi-Tenant AI Service

## The real problem

Kora Home's support assistant began as a notebook and then a script. Now a second shop, Lumen Lighting, wants to use it too, and both want it behind an API their websites and apps can call. The engineering lead has three worries, from things that went wrong at their last company:

- a retry from a phone on a bad network created the same refund request twice;
- one customer's conversation turned up in another customer's history;
- a search for "refund policy" quoted a different company's policy.

You build the service layer: the API, the data model and the retrieval path, with tenant isolation, idempotency and validation designed in from the start.

## What you get

From the project files:

- `kora_data.py`: the two tenants' API keys (with user and admin roles), seed help articles for each shop, and two stand-ins: `embed(text)`, a small deterministic embedding, and `fake_model(question, sources)`, a model that answers from the sources it is given. Swap them for real calls later; nothing else changes.
- `api_check.py`: 29 scenarios that call your API and check status codes, bodies and isolation.

The API takes and returns plain dicts shaped like HTTP, so you can test it without a server:

```python
app = create_app("kora.db")
app.handle({"method": "POST", "path": "/conversations",
            "headers": {"Authorization": "Bearer kora-ada-7f2c"}, "json": {}})
# -> {"status": 201, "headers": {...}, "json": {"id": "..."}}
```

## What you build

### 1. The data model

A SQLite schema (standard library `sqlite3`) for documents with their embeddings, conversations, messages, feedback and idempotency records. **Every row carries a `tenant_id`**, and every query filters on it. Store embeddings as JSON text for now; lesson 3 explains when to move to a vector index.

### 2. The API (`app.py` with `create_app(db_path)`)

| Method and path | Who | What |
|---|---|---|
| `GET /health` | anyone | `200 {"ok": true}` |
| `POST /conversations` | any user | `201 {"id"}`: a new conversation for the caller |
| `GET /conversations/{id}` | its owner | `200 {"id", "messages": [{"id", "role", "content", "sources"}]}` in order |
| `POST /conversations/{id}/messages` | its owner | `{"content"}`: retrieve the tenant's top 3 documents, answer with `fake_model` using those scoring at least 0.2, store both messages, return `201 {"message_id", "reply", "sources"}` |
| `POST /feedback` | the owner of the reply | `{"message_id", "rating": "up" or "down", "comment"}` → `201 {"id"}` |
| `POST /documents` | tenant admins | `{"title", "body"}` → `201 {"id"}`, embedded and searchable at once |
| `GET /search?q=...` | any user | `200 {"results": [{"id", "title", "score"}]}`, the tenant's top 3 |

And the rules that make it safe to run:

- **Auth**: `Authorization: Bearer <key>`; no key or an unknown one is `401`. Non-admins adding documents get `403`.
- **Isolation**: anything belonging to another tenant, or another user's conversation, is `404`, never `403`: do not even confirm it exists.
- **Validation**: an empty message is `422`, one over 4,000 characters is `413`, a bad rating is `422`. Unknown routes are `404`; known routes with the wrong method are `405`.
- **Idempotency**: `POST .../messages` with an `Idempotency-Key` header returns the stored response for a repeat of the same request, stores nothing twice, and returns `409` if the same key comes with a different body.
- **Ids** that cannot be guessed (no 1, 2, 3).
- **Durability**: data survives `create_app` being called again on the same file.

### 3. The write-up (`DESIGN.md`, about one page)

- Your schema, and why each table has the columns and indexes it has.
- How you enforce tenant isolation, and the one place a mistake would leak data. How would Postgres row-level security add a second wall?
- How the message endpoint behaves under a retry, a crash half-way through, and two requests arriving at once.
- What you would change at 100 times the traffic: the vector store, a cache, a queue for slow work, connection pooling.

`python api_check.py` must show no problems.

## Out of scope

A real web server, streaming responses and real model calls. Lesson 1 shows where each fits; Module 6.4 deploys a service like this one.

## Hints

- Write one helper that loads the caller's own conversation (by id, tenant and user) and use it everywhere. Isolation bugs come from the one query that forgot.
- Save the messages and the idempotency record in the same transaction, so a crash cannot leave one without the other.
- Return `404` for "not yours" and "does not exist" alike.
- Run `api_check.py` early and often; it tells you which scenario fails and why.
