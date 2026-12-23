# Project: Resilient Async API Client

## The real problem
Products that depend on a third-party API (a payment provider, a weather service, an AI model) are only as reliable as their client code. You will build the client library that handles failures properly, and prove it with tests that simulate a flaky server, so it works the same way when you later point it at a real model API.

## What you build
A package `resilient_client/` in **your solutions repo** under `m0.3-resilient-client/`.

### Library
`ResilientClient` with an async method `get_json(path, params=None)` that:
1. Uses `httpx.AsyncClient` with a base URL passed in the constructor, a per-request timeout, and a total deadline for the whole call including retries.
2. Retries transient failures only (timeouts, connection errors, `429`, `500`, `502`, `503`, `504`) with exponential backoff and jitter. Never retries other `4xx`. The sleep function and random source are injectable.
3. Honours a `Retry-After` header (in seconds) when present.
4. Rate limits itself with a token bucket (reuse E04) with a monotonic injectable clock.
5. Raises specific exceptions you define: `TransientError` (gave up after retries, includes the last status or error) and `PermanentError` (non-retryable status, includes status code).
6. Never includes the `Authorization` header value in logs or exception messages.

`fetch_many(client, paths, limit)` runs many `get_json` calls with at most `limit` concurrent and returns results in input order, using exceptions as values where one call fails (so one bad call does not cancel the rest).

### Tests (pytest, no real network)
At least 12 tests using `httpx.MockTransport` (or an equivalent fake) covering: success on first try, success after two failures with the exact backoff schedule recorded by a fake sleep, giving up after the maximum attempts, a `404` not retried, `Retry-After` honoured, a timeout retried, rate limiting delaying requests with a fake clock, concurrency never exceeding the limit, order preserved, secrets not leaking into error messages.

### Demo
`demo.py` that calls any public JSON API of your choice that needs no key, with a short README note naming it and showing the output of one run. The demo must read the base URL from the command line, not hard-code it.

## Out of scope
No caching, no persistence, no CLI framework.

## Hints
- Reuse exercises E01 to E04.
- Write the tests for failure behaviour first. They define the library.
