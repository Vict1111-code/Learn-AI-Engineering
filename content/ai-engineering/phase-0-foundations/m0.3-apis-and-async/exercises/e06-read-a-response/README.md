# E06. Read the answer, then decide what to do

**Scenario.** A logistics company in Kano checks parcel status with a courier's API. Its old client looked only at the body, so a `503 Service Unavailable` page was read as "parcel unknown", and a `429` was retried at once, a hundred times. The new client reads an HTTP response the way lesson 1 says, number first, then headers, then body, and lets one small function decide: done, wait and retry, or stop.

**Task.** In `solution.py` write two functions.

1. `parse_response(raw: str) -> dict` reads a raw HTTP/1.1 response: a status line (`HTTP/1.1 503 Service Unavailable`), header lines (`Name: value`), an empty line, then the body. Lines end with `\r\n`, but accept plain `\n` too. Return `{"status": 503, "reason": "Service Unavailable", "headers": {...}, "body": "..."}`. Header names become **lower case**, values are stripped, and a header that appears twice is joined with `", "`. The body is everything after the first empty line, unchanged (it may be empty). A status line that is not `HTTP/1.x`, a status that is not three digits, or a header line without `:` raises `ValueError`.
2. `decide(response, attempt, *, max_attempts=3, base_delay=0.5, max_wait=60) -> tuple`. `attempt` is how many tries have been made so far, counting this one (1 for the first).
   - `2xx`: `("done", None)`.
   - `429`, `500`, `502`, `503`, `504` are worth another try. If `attempt >= max_attempts`: `("give up", "status 503 after 3 attempts")`. Otherwise the wait is the `retry-after` header when it is a whole number of seconds (`"30"`), else `base_delay * 2 ** (attempt - 1)`. If that wait is above `max_wait`: `("give up", "server asks to wait 120 s")`. Otherwise `("retry", wait)` with the wait as a float.
   - Anything else (`400`, `401`, `404`, `422`, a `3xx` the client does not follow): `("stop", "status 404")`.

**Why this is a piece of the project.** The project's client must retry only transient failures, honour `Retry-After`, and give up with a clear reason. This function is that decision, separated from the network so you can test every branch.

**What if** `Retry-After` says `3600`? A user will not wait an hour for a page. Giving up with the reason lets the caller show a friendly message, or try again much later in the background.

**What if** `Retry-After` is a date (`Wed, 21 Oct 2026 07:28:00 GMT`)? HTTP allows that form too. Here you fall back to your own backoff; a full client would read the date. Either way, never crash on a header you did not expect.
