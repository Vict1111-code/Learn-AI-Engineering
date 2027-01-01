# Worked examples: Service architecture and data stores

## Example 1. Which request shape?

| Work | Typical time | Shape |
|---|---|---|
| Classify a support ticket | 1 to 2 s | Synchronous |
| Answer a chat message | 3 to 15 s | Streaming, so the first words appear in under a second |
| Summarise a 2-hour call recording | Minutes | Background job: `202` with a job id, then poll or webhook |
| Re-embed a tenant's 50,000 documents | Tens of minutes | Background job, split into batches |

**Scenario.** *A product manager asks for "the summary to appear when the upload finishes".* That is a background job with a notification, not a request that waits for minutes.

## Example 2. A retry with and without an idempotency key

```python
refunds = []
seen = {}

def create_refund(order, key=None):
    if key in seen:
        return seen[key]
    refunds.append(order)
    response = {"refund": len(refunds), "order": order}
    if key:
        seen[key] = response
    return response

create_refund("K-48213"); create_refund("K-48213")              # response lost, app retries
create_refund("K-77120", key="a1f3"); create_refund("K-77120", key="a1f3")
print(refunds)
```

It prints:

```text
['K-48213', 'K-48213', 'K-77120']
```

**Scenario.** *Finance finds two refunds for one order.* The first pair had no key, so the retry created a second refund; the keyed pair created one.

## Example 3. The answer cache key

| Key | What goes wrong |
|---|---|
| question | Lumen's customer gets Kora's refund policy |
| tenant + question | After the v4 prompt ships, old v3 answers keep coming back |
| tenant + prompt version + model + normalised question, cleared when a cited document changes | Safe to reuse |

**Scenario.** *The cache hit rate drops after you add the prompt version to the key.* That is the cache no longer serving answers it should not; the old hit rate was partly wrong answers.

## Example 4. Four places a tenant can leak

| Store | The check |
|---|---|
| Database | Every query filters on the caller's tenant; RLS as a second wall |
| Vector index | Filter by tenant before ranking, or one index per large tenant |
| Cache | Tenant (and user, for personal answers) in the key |
| Traces and eval sets | Hashed tenant id on every span; eval cases kept per tenant |

**Scenario.** *A security questionnaire asks "how do you isolate customer data?".* Answer per store, and point to the cross-tenant tests that run in CI.

## Example 5. Scrolling up: offset pages against keyset pages

Exercise 6 in miniature. A chat has 25 messages; the app shows the newest 10, then asks for the next 10 while a new reply arrives.

```python
chat = list(range(1, 26))                      # message numbers 1..25, newest last


def offset_page(msgs, page, size=10):          # "skip page*size from the newest"
    newest_first = msgs[::-1]
    return sorted(newest_first[page * size:(page + 1) * size])


def keyset_page(msgs, before=None, size=10):   # "the size messages just before number N"
    older = [m for m in msgs if before is None or m < before]
    return older[-size:]


first = offset_page(chat, 0)
chat.append(26)                                # a reply arrives while the user scrolls up
second = offset_page(chat, 1)
print("offset:", first, second, "shown twice:", sorted(set(first) & set(second)))

chat = list(range(1, 26))
first = keyset_page(chat)
chat.append(26)
second = keyset_page(chat, before=first[0])
print("keyset:", first, second, "shown twice:", sorted(set(first) & set(second)))
```

It prints:

```text
offset: [16, 17, 18, 19, 20, 21, 22, 23, 24, 25] [7, 8, 9, 10, 11, 12, 13, 14, 15, 16] shown twice: [16]
keyset: [16, 17, 18, 19, 20, 21, 22, 23, 24, 25] [6, 7, 8, 9, 10, 11, 12, 13, 14, 15] shown twice: []
```

**Scenario.** *A customer sends a screenshot where the same message appears twice in the history.* The app paged with an offset. With "the 10 before number 16" a new message cannot move the pages, because the cursor points at a message, not at a position.

*What if* the user deletes a message while scrolling? With an offset the pages move the other way and one message is skipped; with a keyset cursor nothing moves, because the cursor still names a message number.

## Example 6. A job that runs twice

Queues deliver "at least once" (lesson 4). Here a worker sends an email, then dies before it can mark the job done, so the queue hands the job out again.

```python
class EmailService:
    """A stand-in for an email provider that accepts an idempotency key, as many do."""
    def __init__(self):
        self.sent, self.keys = [], set()

    def send(self, to, text, key=None):
        if key is not None and key in self.keys:
            return
        self.sent.append(to)
        if key is not None:
            self.keys.add(key)


def run(use_key):
    email, queue, first_try = EmailService(), ["call-114"], True
    while queue:
        job = queue.pop(0)
        try:
            email.send("ada@example.com", "Summary of your call", key=job if use_key else None)
            if first_try:
                first_try = False
                raise RuntimeError("worker died before marking the job done")
        except RuntimeError:
            queue.append(job)                 # at least once: the job is handed out again
    return len(email.sent)


print("emails without a key:", run(use_key=False))
print("emails with the job id as key:", run(use_key=True))
```

It prints:

```text
emails without a key: 2
emails with the job id as key: 1
```

**Scenario.** *Customers complain that some call summaries arrive twice.* The worker was fine; the queue did what queues do. Passing the job id as an idempotency key to the email service makes the second run harmless.

*What if* the email service had no idempotency key? Then record "summary sent for call-114" in your own database in the same step as the send, and check it before sending; the window for a duplicate gets very small, though only a key at the provider closes it completely.

## Example 7. Both messages, or neither

Lesson 2 says to save the user's message and the reply in one transaction. SQLite, which the page can run, shows what that buys when the server dies half-way.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE messages (conversation TEXT, seq INTEGER, role TEXT, content TEXT)")


def save_turn(question, answer, crash=False):
    with db:                                  # one transaction: all or nothing
        db.execute("INSERT INTO messages VALUES ('c1', 1, 'user', ?)", (question,))
        if crash:
            raise ConnectionError("the server restarted half-way")
        db.execute("INSERT INTO messages VALUES ('c1', 2, 'assistant', ?)", (answer,))


try:
    save_turn("Is my fridge still under guarantee?", "Yes, until March 2027.", crash=True)
except ConnectionError as e:
    print("error:", e)
print("rows after the crash:", db.execute("SELECT COUNT(*) FROM messages").fetchone()[0])
save_turn("Is my fridge still under guarantee?", "Yes, until March 2027.")
print("rows after the retry:", db.execute("SELECT role, content FROM messages ORDER BY seq").fetchall())
```

It prints:

```text
error: the server restarted half-way
rows after the crash: 0
rows after the retry: [('user', 'Is my fridge still under guarantee?'), ('assistant', 'Yes, until March 2027.')]
```

**Scenario.** *After a deploy, some conversations show a question with no answer.* The two inserts ran as separate statements, and the restart fell between them. Inside `with db:` the half-saved turn is rolled back, and the retry stores it whole.

*What if* the idempotency record were saved outside that transaction? A crash between the two could leave a stored key with no stored messages, and the retry would get back an empty "success". Keep the key, the question and the reply in the same transaction.
