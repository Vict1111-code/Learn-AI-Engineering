---
id: c02
title: "Assembling the context: structure, order, budgets and caching"
minutes: 65
---

## In plain words

Packing a bag for a long bus journey is a good picture. You label the pouches so you can find things, you put the things you use every trip at the bottom where they stay, and the snack for today on top. When the bag is too small, you decide in advance what stays home, instead of finding out at the door. A context builder does the same for every model call: clear labels, steady parts first, and a planned way to drop or shorten things. The one thing to remember: one tested function should build every call, so nothing is left to chance.

## Concept

Once you know what should go into a call, you still have to put it together. The same material, arranged differently, gives different answers and different bills. Three decisions matter on every call:

1. **Structure**: label each part so the model can tell instructions from documents from conversation from tool output.
2. **Order**: put things where they help the model most and where they let the provider reuse work from the last call.
3. **Budget**: when everything does not fit, drop or shorten parts in a planned order, never by accident.

You write this once as a function, often called a **context builder**, that every call goes through. It is ordinary code, so it can be tested.

## Deep dive

**Structure with clear labels.** Wrap each kind of content in its own labelled section. Anthropic's guidance suggests XML-style tags, and they work well with other models too:

- each document in `<document>` with a `<source>` and `<document_content>`;
- the facts the system knows in `<facts>` or `<notes>`;
- the user's question in `<question>`.

Labels let your instructions refer to parts ("answer only from the documents"), make prompt injection harder to pass off as instructions (Module 4.3), and make your logs readable.

**Order for quality.** For long inputs (Anthropic's guide says 20,000 tokens or more), put the long documents **near the top** and the question and final instructions **at the end**. In Anthropic's tests, putting the question after the documents improved answer quality by up to 30 percent on complex, multi-document tasks. For long documents, also ask the model to quote the relevant parts first and then answer from the quotes.

**Order for cost: prompt caching.** Providers can reuse the work of processing a prompt **prefix** they have seen recently. If two calls start with the same 10,000 tokens, the second can read those tokens from a cache at a fraction of the price and much faster. The key word is **prefix**: the match is exact, from the first token, and stops at the first difference.

- Anthropic builds the prefix in the order **tools, then system, then messages**. You mark where the reusable part ends with `cache_control` (or turn on automatic caching). At the time of writing, a 5-minute cache write costs 1.25 times the normal input price and a cache read 0.1 times (less on some newer models); the newest models need at least 512 tokens to cache.
- OpenAI caches automatically for prompts of at least 1,024 tokens, with cached input at 0.1 times the normal price or less on many models.
- Prices and minimums change, so check your provider's page before you plan a budget.

Both providers give the same advice: **static content first, changing content last**. Tools, system prompt and fixed documents go first; the conversation, today's date and the user's question go last. One innocent line can ruin it: a system prompt that starts with `Current time: 14:03:27` changes every second, so nothing after it is ever cached. Put the time at the end, or round it to the day.

The two kinds of order fit together: **tools and system prompt, then long stable documents, then history, then the question**.

**Budgets with priorities.** Give every part a priority and a token cost, then fill the budget from the most important part down:

1. Never dropped: system prompt, tool definitions, the latest user message.
2. Usually kept: notes and facts about the task, the best retrieved passages.
3. Kept if room: older history (newest first), lower-ranked passages.
4. Dropped first: old tool results, examples beyond the first few.

When an item is too big to fit whole, decide per kind whether it may be **shortened** (cut a passage, summarise a tool result) or must be **all or nothing** (a tool call and its result must stay together, and a half-sent JSON object is worse than none). Exercise 1 builds exactly this.

**Count before you send.** Use the provider's token counting, keep a safety margin for the model's answer (the window holds input **and** output), and log the size of each part. When a call fails for being too long, the log tells you which part grew.

## Technical example

A small context builder that fills a budget by priority, then puts the stable parts first so the prefix can be cached:

```python
def tokens(text):
    return max(1, len(text) // 4)          # rough planning estimate: about 4 characters per token

parts = [
    {"name": "system",   "text": "You answer questions about leave policy. " * 20, "priority": 0, "stable": True},
    {"name": "policy",   "text": "Annual leave is 20 days. " * 120,                 "priority": 1, "stable": True},
    {"name": "old_chat", "text": "Earlier turns about payroll. " * 150,             "priority": 3, "stable": False},
    {"name": "notes",    "text": "Employee is in Lagos office, joined 2024. ",     "priority": 1, "stable": False},
    {"name": "question", "text": "How many leave days do I have left?",             "priority": 0, "stable": False},
]

def build(parts, budget):
    kept, used = set(), 0
    for p in sorted(parts, key=lambda p: p["priority"]):
        if used + tokens(p["text"]) <= budget:
            kept.add(p["name"])
            used += tokens(p["text"])
    ordered = [p for p in parts if p["stable"] and p["name"] in kept] + \
              [p for p in parts if not p["stable"] and p["name"] in kept]
    return [p["name"] for p in ordered], used

for budget in (2_500, 1_000, 500):
    print(budget, build(parts, budget))
```

It prints:

```text
2500 (['system', 'policy', 'old_chat', 'notes', 'question'], 2060)
1000 (['system', 'policy', 'notes', 'question'], 973)
500 (['system', 'notes', 'question'], 223)
```

The old chat goes first because it has the lowest priority. At 500 tokens even the policy no longer fits, and the honest answer becomes "I can't see the policy right now", which your code should detect rather than let the model guess. Notice also that the stable parts always come first, whatever was dropped, so the cached prefix survives from call to call.

## Real-life scenario

A legal team's assistant answers questions about a 60-page contract. Each question costs about the same and takes eight seconds before the first word. The prompt is built as: question, then today's date and time, then the contract, then the instructions.

Two changes fix it. The contract moves to the top, after a fixed system prompt, and the question moves to the end, which makes answers about clauses deep in the document more accurate. The timestamp moves to the end too, so the system prompt and the contract form an identical prefix on every question. From the second question on, most of the input is read from the cache: the bill for input falls sharply and the wait before the first word drops to a couple of seconds.

**What if** the assistant rebuilt the contract text from the PDF on every call, with a page header that included the time of extraction? The prefix would differ every time and the cache would never hit. Caching rewards byte-for-byte stable input.

## Common mistakes

- A timestamp, request id or random example order near the start of the prompt, breaking the cache.
- Long documents placed after the question.
- Dropping content by accident, when the provider cuts or rejects an over-long prompt, instead of by priority in your code.
- Forgetting to leave room for the answer.
- Splitting a tool call from its result when trimming history.

## Check yourself

1. Why does a prompt cache depend on order?
2. Where should the question go when the prompt contains several long documents?
3. Give the four priority levels you would use for a support agent, with an example of each.
4. A system prompt starts with the current time to the second. What does that do to caching, and how do you fix it?
