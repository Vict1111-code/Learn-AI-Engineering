# E06. Page through a long conversation

**Scenario.** Chidi has talked to Kora's assistant about one fridge for three weeks: 240 messages. When he opens the chat, the app should show the **last 10**, and when he scrolls up, **10 more**, and so on, without a message shown twice or skipped, even when the assistant replies while he is scrolling. The first version used "page 2 = skip 10, take 10", and every new message pushed the pages down by one, so Chidi saw the same message twice. You write keyset pagination instead: each page says "give me the 10 messages just before number N".

Only the Python standard library is needed.

**Task.** In `solution.py`. A message is a dict `{"id", "tenant", "conversation", "seq", "role", "content"}`, where `seq` numbers the messages of one conversation (1, 2, 3, ...). The list you get is in no particular order and holds many tenants and conversations.

- `page(messages, tenant, conversation, limit=10, before=None)`:
  - `limit` must be an `int` from 1 to 50 (a `bool` is not accepted), else raise `ValueError`.
  - Take only the messages of this tenant **and** this conversation, and, if `before` is given, only those with `seq < before`.
  - The page holds the `limit` **newest** of them, in **oldest-first** order, so the app can print them top to bottom.
  - Return `{"items": [...], "next_before": ...}`, where `next_before` is the `seq` of the first (oldest) item on the page if older messages are left, and `None` if this page reaches the start of the conversation (or is empty).
- `walk(messages, tenant, conversation, limit=10)`: follow `next_before` from the newest page back to the start. Return the pages as lists of `seq` numbers, newest page first, leaving out empty pages.

**Why this is a piece of the project.** The project's `GET /conversations/{id}` returns the whole history. For a real app, add `?limit=10&before=...` to it with this function behind the query. In SQL it is `WHERE tenant_id = ? AND conversation_id = ? AND seq < ? ORDER BY seq DESC LIMIT ?`, which the index on `(tenant_id, conversation_id, seq)` from lesson 2 answers at once, however long the chat.

**What if** you used `OFFSET` instead? "Skip 10, take 10" counts from the newest message. When a new reply arrives, every message moves one place back, so the next page starts one message too early and shows one message twice. It is also slower: the database must walk through all the skipped rows, every time.

**What if** two messages could have the same `seq`? Then "before 16" would silently drop one of them. That is why lesson 2 puts a unique index on `(tenant_id, conversation_id, seq)`: the cursor must point at exactly one row.

*Adapted from the 01 Edu subject [real-time-forum](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/03-Full-Stack-JS/real-time-forum), rewritten for this course.*
