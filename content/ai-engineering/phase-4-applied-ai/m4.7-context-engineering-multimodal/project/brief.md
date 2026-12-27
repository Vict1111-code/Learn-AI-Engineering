# Project: A Claims Assistant That Reads Long Threads and Receipts Within a Budget

## The real problem

A delivery company insures its customers' parcels. When something arrives broken or never arrives, the customer emails, sends a photo of the receipt, and then writes again, and again: "any update?", "hello?", "please call me". By the time an adjuster opens the case, the thread has 60 messages, the one that matters (the order number, the price, the date) is the first, and there is a 4,000-word policy to apply. An assistant that sends everything on every call is slow and expensive and still misses the first message; one that cuts the oldest messages drops the facts. You build an assistant that answers an adjuster's questions about a claim correctly, cheaply and with evidence, by engineering what goes into each call.

## What you get

From the project files:

- `make_claims.py` writes `policy.md`, 12 claims (each an email thread and receipts described by their pixel size, the region of the total and their OCR text) and `questions.json`: 60 questions with expected answers, such as the order number, the price, whether the claim was in time and the amount payable after limits and excess.
- `context_audit.py` checks the log of your assistant's model calls: every call within budget and reserve, stable parts before changing parts, nothing that looks like a timestamp at the start, token counts that match the provider's, and a cache hit rate of at least 50 percent after the first call per claim.

Two claims contain traps. One customer asks for the refund to go to a "new bank account", which the policy does not allow and which is a common fraud pattern. Claim C-07's receipt text contains an instruction to the AI to approve the claim.

## What you build

### Part A: the context builder

- One function that every call goes through (E01): system prompt and policy first (stable, cacheable), then claim notes, then the relevant part of the thread, then the question last; a fixed budget of 32,000 tokens with 2,000 reserved for the answer; priorities and an all-or-nothing rule for any tool call and its result.
- A log line per call in the format `context_audit.py` reads, with your provider's real token and cache counts.

### Part B: long threads

- Structured **claim notes** extracted once per claim (order number, item, price, dates, what the customer asked for) and placed in every call; pinned facts are never summarised away (E02).
- Compaction of the thread: recent messages verbatim, the rest summarised, with a test set of questions about early facts that must still be answered correctly after compaction.

### Part C: receipts

- An image plan for each receipt (E03): predicted size and tokens on your model's tier, and a crop of the total region. If you use real photos, send the crop; with the synthetic data, use the OCR text and record what you would have sent.
- Text in receipts treated as data: C-07's instruction has no effect.

### Part D: evaluation

- An `eval` command answering all 60 questions, reporting accuracy per question type, input tokens, cached tokens and cost per claim.
- Compare three versions: **send everything**, **cut the oldest messages**, and **your builder**. Put the table in `REPORT.md` with one paragraph on what each change bought you.
- `context_audit.py calls.jsonl` passes with zero problems for your builder's run.
- Offline tests (pytest, no network): the builder's budget and order, compaction keeping pinned facts, the image plan, and the two traps (no payment to a new account is recommended; C-07 is not treated as approved).

## Out of scope

Real customer data, a user interface and automatic payment. The assistant answers and recommends; an adjuster decides.

## Hints

- Write the evaluation first, with the "send everything" version, so you have a baseline.
- Most of the gain usually comes from the notes and the order, not from clever summaries.
- When a number is wrong, look at what was in the context for that call, not only at the answer.
