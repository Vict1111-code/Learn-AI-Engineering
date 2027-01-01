---
id: c02
title: Storing conversations, messages and feedback
minutes: 50
---

## In plain words

Think of a clinic's patient folders. Every visit note goes into the right patient's folder, in the order the visits happened, with who wrote it and which medicine was given. When a patient comes back with a problem, the doctor can read exactly what happened last Tuesday and why. When a patient leaves the clinic for good, their folder can be found and removed. The one thing to remember: keep every message in order, in the right folder, with a note of how each answer was made.

## Concept

An AI product remembers more than it seems. Each conversation is a list of messages; each assistant message came from some model, prompt version and set of retrieved sources; users rate replies; admins add documents. Where you put all that decides whether you can show a user their history, debug a bad answer from last Tuesday, build an eval set from real traffic (Module 5.1), delete someone's data when they ask, and keep one customer's data away from another's.

For this kind of data a plain **relational database** (Postgres in production, SQLite for learning and tests) is the right default. The data has clear relationships (a message belongs to a conversation, feedback belongs to a message), you need transactions, and you will ask questions you did not plan for. "Show me every thumbs-down on prompt version v7 for tenant Lumen last week" is one SQL query.

A minimal schema:

| Table | Key columns |
|---|---|
| `conversations` | `id`, `tenant_id`, `user_id`, `created_at` |
| `messages` | `id`, `tenant_id`, `conversation_id`, `seq`, `role`, `content`, `sources`, `model`, `prompt_version`, `input_tokens`, `output_tokens`, `created_at` |
| `feedback` | `id`, `tenant_id`, `message_id`, `user_id`, `rating`, `comment`, `created_at` |
| `documents` | `id`, `tenant_id`, `title`, `body`, `embedding`, `embedding_model`, `updated_at` |

## Deep dive

**Every row carries `tenant_id`.** Even where you could reach it through a join (a message's tenant is its conversation's tenant), store it on the row. Then every query can filter on it directly, an index can start with it, and lesson 5's row-level security policies stay simple.

**Order explicitly.** Messages need a `seq` number within their conversation. Timestamps are not enough: two messages saved in the same millisecond, or on servers whose clocks differ slightly, come back in the wrong order. An index on `(tenant_id, conversation_id, seq)` makes "load this conversation" fast and ordered.

**Record how each answer was made.** On every assistant message store the model, the prompt version, token counts and the ids of the sources used. When a user reports a wrong answer, you can see exactly what produced it. When you compare prompt versions (Module 5.2), you can group by the column. When finance asks why costs doubled, you can add up the tokens.

**Feedback points at a message.** A thumbs-down is about one reply, not the whole conversation, so `feedback.message_id` references the message. Only the owner of that reply should be able to rate it, and only assistant messages can be rated.

**Ids that cannot be guessed.** Use random ids (UUIDs) for anything that appears in a URL. With 1, 2, 3, a curious user changes `/conversations/41` to `/conversations/42`, and one missing check becomes a data leak. Random ids are not a security control on their own, but they turn a guessing game into an impossible one.

**Transactions.** Saving a user message, the assistant reply and the idempotency record should be one transaction: either all three are stored or none. Otherwise a crash half-way through leaves a question with no answer, or an answer that a retry will create a second time.

**Deletion and retention.** People can ask you to delete their data, and laws such as the EU's GDPR and Nigeria's NDPA give them that right. Design for it: deleting a user should delete or anonymise their conversations, messages and feedback, and you should know which other places hold copies (traces, caches, eval sets). Decide how long conversations are kept and automate it.

**JSON columns, sparingly.** Postgres `jsonb` is handy for things that vary, like the list of source ids or provider-specific metadata. Keep anything you filter or join on as a real column.

## Technical example

The schema in SQLite, with a tenant-scoped "load conversation" query:

```python
import json, sqlite3, uuid

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE conversations (id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL, user_id TEXT NOT NULL);
CREATE TABLE messages (id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL, conversation_id TEXT NOT NULL,
  seq INTEGER NOT NULL, role TEXT NOT NULL, content TEXT NOT NULL, sources TEXT, prompt_version TEXT);
CREATE UNIQUE INDEX messages_by_conversation ON messages (tenant_id, conversation_id, seq);
""")
conv = uuid.uuid4().hex
db.execute("INSERT INTO conversations VALUES (?, 'kora', 'ada')", (conv,))
with db:  # one transaction: both messages or neither
    db.execute("INSERT INTO messages VALUES (?, 'kora', ?, 1, 'user', 'How long do refunds take?', NULL, NULL)",
               (uuid.uuid4().hex, conv))
    db.execute("INSERT INTO messages VALUES (?, 'kora', ?, 2, 'assistant', '7 to 10 working days.', ?, 'v3')",
               (uuid.uuid4().hex, conv, json.dumps(["doc-refunds"])))

def load(tenant, user, conversation_id):
    owner = db.execute("SELECT 1 FROM conversations WHERE id = ? AND tenant_id = ? AND user_id = ?",
                       (conversation_id, tenant, user)).fetchone()
    if owner is None:
        return None  # not found, or not yours: the caller cannot tell which
    return db.execute("SELECT seq, role, content FROM messages WHERE tenant_id = ? AND conversation_id = ? "
                      "ORDER BY seq", (tenant, conversation_id)).fetchall()

print(load("kora", "ada", conv))
print(load("kora", "tobi", conv))
print(load("lumen", "ada", conv))
```

It prints:

```text
[(1, 'user', 'How long do refunds take?'), (2, 'assistant', '7 to 10 working days.')]
None
None
```

The ownership check uses all three of id, tenant and user. The unique index also stops two messages getting the same `seq`.

## Real-life scenario

A tutoring startup stored each chat as one JSON blob per conversation. It worked until they wanted to know which of their three prompt versions got the most thumbs-down from students. The thumbs were inside the blobs, the prompt version was not recorded at all, and answering meant downloading every conversation and parsing it in a notebook. They moved to the table design above, recorded prompt version and model on each assistant message, and the question became a ten-line query that ran in a second.

**What if** they had kept the blobs but added the prompt version inside them? They could have answered that one question, slowly. The next question ("is it worse for one school?") would have needed another notebook.

## Common mistakes

- Storing the tenant only on the conversation, then forgetting the join in one query.
- Ordering messages by timestamp alone.
- Not recording model, prompt version and sources on each reply.
- Sequential ids in URLs.
- Saving the user message and the reply in separate transactions.
- No plan for deleting a user's data, including copies in caches and traces.

## Check yourself

1. Why store `tenant_id` on `messages` when the conversation already has it?
2. What should happen if the server crashes after saving the user's message but before saving the reply?
3. Write the SQL for "thumbs-down rate per prompt version, last 7 days, for one tenant".
4. A user asks you to delete their account. List every place their data may live in an AI service.
