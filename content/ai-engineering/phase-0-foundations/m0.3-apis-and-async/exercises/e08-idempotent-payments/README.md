# E08. Pay once, however many times they ask

**Scenario.** A mobile-money service gets a payment request from a phone on a weak network in a market. The phone times out and sends the same request again, with the same `Idempotency-Key`, while the first one is **still being processed**. Example 3 of this module shows the client's side. Now you write the server's side: the customer must be charged once, and both requests must get the same answer.

**Task.** In `solution.py` write a class `IdempotentHandler`.

- `IdempotentHandler(process)` takes an async function: `await process(body)` does the real work (moves the money) and returns a result.
- `async def handle(self, key, body)`:
  - If `key` is `None`, call `process(body)` every time and return its result. Nothing is remembered.
  - The first time a key is seen, call `process(body)` once and remember the body and the result.
  - The same key with the same body again returns the remembered result **without** calling `process`. If the first call is still running, wait for it and return its result; do not start a second one.
  - The same key with a **different** body raises `ValueError` (a real API answers `422`): a key belongs to one request only.
  - If `process` raises, every caller waiting on that key gets the same exception, and the key is **forgotten**, so a later retry may try again.

**Hint.** Remember an `asyncio.Future` (or a task) per key, not only the final result. A second caller can `await` the same future.

**Why this is a piece of the project.** Your client retries timeouts. That is only safe for a `POST` when the server does this. When you later call a real payment or model API, look for its idempotency header and send one key per logical request, the same key on every retry.

**What if** the server only checked "have I finished this key?" and not "am I working on it now"? Both requests arrive before the first finishes, both see nothing, and the customer pays twice. The gap is a few hundred milliseconds, which is exactly when a phone gives up and retries.

**What if** a failed payment kept its key? Then the customer's honest retry would get the old error forever. Only a result that really happened is remembered.

**Real APIs differ in the details.** Some wait for the first request, as here. Others, such as Stripe, answer a retry that arrives while the first request is still running with a conflict error, and the client tries again a moment later. Some also keep a server error under the key. Either way only one payment happens; read your provider's documentation before you rely on one behaviour.
