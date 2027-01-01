---
id: c01
title: How HTTP APIs work
minutes: 35
---

## In plain words

HTTP is like passing a note across a shop counter and getting a note back. Your note says what you want and where (the method and the address), who you are (the headers), and sometimes it carries a parcel (the body). The shop's note starts with a number that says how it went: 200 means fine, 404 means "we don't have that", 429 means "too many of you, wait", 500 means "our fault". The person at the counter does not remember you, so every note must carry everything they need. The one thing to remember: read the number first, then the headers, then the body.

## Concept

HTTP is a request and response protocol between a **client** and a **server**. The client sends a request (a method, a URL, headers and sometimes a body); the server sends back a response (a status code, headers and usually a body). Each request is independent: the protocol itself is stateless, so anything the server needs to know (who you are, which page you want) must be in the request, usually in a header such as `Authorization`.

An **API** built on HTTP exposes operations as URLs. Most return **JSON**, a text format for objects, lists, strings, numbers and booleans. The AI model APIs you will use in Phase 4 are exactly this: you POST a JSON body containing your prompt and receive a JSON body containing the answer.

## Deep dive

**Methods.** `GET` reads, `POST` creates or triggers something, `PUT` replaces, `PATCH` changes part of a resource, `DELETE` removes. `GET` and `PUT` and `DELETE` are meant to be *idempotent*: sending them twice has the same effect as once. `POST` is not, which matters for retries (below).

**Status codes.** The first digit tells you the story. `2xx` success (`200 OK`, `201 Created`). `3xx` redirection. `4xx` the client did something wrong (`400` bad request, `401` not authenticated, `403` not allowed, `404` not found, `422` valid shape but invalid content, `429` too many requests). `5xx` the server failed (`500`, `502`, `503`, `504`). A key engineering rule follows: **retry `5xx` and `429` (maybe), never retry other `4xx`**, because repeating a bad request just fails again.

**Headers.** Metadata on both sides: `Content-Type: application/json`, `Authorization: Bearer <token>`, `Retry-After: 30` (the server telling you how long to wait), rate-limit headers. Learn to print headers when debugging.

**JSON and validation.** Never assume the response has the shape you expect. Parse it, check the fields you need, and fail with a clear error. A third-party API can add, rename or drop fields without telling you.

**Timeouts.** The default in many libraries is *no timeout*: your program can hang forever if the server accepts the connection and then stops answering. Always set one. Distinguish the time to connect from the time to receive data.

**Authentication.** Most APIs identify you with a key sent in a header. Treat it as a secret (see M0.2). Keys can usually be scoped and capped; use the least privilege and a spending limit.

## Technical example

```python
# not runnable: fragment
import httpx

resp = httpx.get(
    "https://api.example.com/v1/items",
    params={"limit": 10},
    headers={"Authorization": f"Bearer {token}"},
    timeout=httpx.Timeout(10.0, connect=3.0),
)
if resp.status_code == 429:
    wait = int(resp.headers.get("Retry-After", "1"))
elif resp.is_success:
    items = resp.json()["items"]          # validate before you trust it
else:
    resp.raise_for_status()
```

## Real-life scenario

A mobile-money app checks a customer's balance by calling a partner bank's API. One evening the bank's server is overloaded and returns `503` for a few minutes. Version 1 of the app has no retry and no timeout: customers see an infinite spinner, tap again, and every tap sends another request, making the overload worse.

Version 2 sets a 5 second timeout, retries `503` twice with growing waits, and then shows "Balance unavailable, try again shortly". The customer gets an honest answer; the bank's server gets breathing room.

*What if the app retried a "transfer money" POST on a timeout?* The first request might actually have succeeded. A blind retry sends the money twice. This is why non-idempotent calls need an **idempotency key** (a unique id the server uses to ignore duplicates) before they are safe to retry.

## Common mistakes

- No timeout on requests.
- Retrying every error, including `400` and `401`.
- Trusting the shape of a JSON response.
- Printing the `Authorization` header in logs.

## Check yourself

1. Which status codes are safe to retry and which are not? Why?
2. Why is retrying a POST risky and what makes it safe?
3. What does "stateless" mean for how you send credentials?
4. What does a `Retry-After` header tell your client?
