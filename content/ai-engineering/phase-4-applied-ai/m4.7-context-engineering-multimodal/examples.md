# Worked examples: Context engineering and multimodal inputs

## Example 1. Where does the budget go?

One call from a support agent on its twentieth step, before and after context engineering:

| Part | Before (tokens) | After (tokens) | What changed |
|---|---|---|---|
| System prompt | 1,800 | 900 | rules that testing never needed were removed |
| Tool definitions (24 tools) | 6,200 | 1,900 | only the 7 tools this agent uses |
| Retrieved passages | 9,000 | 3,000 | top 4 passages instead of top 12 |
| Old tool results | 38,000 | 1,100 | one-line stubs with handles |
| Conversation | 12,000 | 4,500 | recent turns verbatim, older ones summarised |
| Notes (facts so far) | 0 | 300 | new, pinned near the top |
| **Total** | **67,000** | **11,700** | |

**Scenario.** *Which change should come first?* The old tool results: they were more than half of the prompt and almost none of it was read again.

## Example 2. Order for caching

Two layouts of the same prompt for a document assistant, asked ten questions in a row:

| Layout | First block | Cached on later calls |
|---|---|---|
| A | `Today is 2026-12-27 14:03:27` | nothing: the first block changes every call |
| B | system prompt, then the 30,000-token document, then the date, then the question | system prompt and document |

```python
system, doc, date, question = 800, 30_000, 12, 60
calls = 10
layout_a = calls * (system + doc + date + question) * 1.0
first = (system + doc + date + question) * 1.25
later = (system + doc) * 0.1 + (date + question) * 1.25
layout_b = first + (calls - 1) * later
print(f"layout A {layout_a:,.0f}  layout B {layout_b:,.0f}  ({layout_b / layout_a:.0%} of A)")
```

It prints:

```text
layout A 308,720  layout B 67,120  (22% of A)
```

The units are "tokens at the normal input price". With the prices of lesson 2, layout B costs about a fifth of layout A, and it is faster too.

## Example 3. Text, image or both?

| Input | Send as | Why |
|---|---|---|
| A contract exported from Word as PDF | extracted text | the text is exact and cheap |
| A photo of a handwritten delivery note | image, cropped | the text is not available any other way |
| A sales chart in a slide deck | image plus the slide's title and notes as text | the meaning is in the picture |
| A scanned 40-page lease | text from OCR for search, page images for the pages a question needs | cheap to search, accurate to check |
| A one-hour meeting recording | transcript with timestamps; frames only when the screen matters | the words carry most of the meaning |

**Scenario.** *A teammate sends every page of every PDF as an image "to be safe".* For digital PDFs that multiplies the cost and makes quoting harder. Send text when the text exists.

## Example 4. A compaction that lost the important part

A summary written for brevity: "Customer reported a delivery problem; agent investigated and opened a trace." A summary written for recall: "Order A-1001, paid 18,500 naira, expected 14 Dec, not delivered by 16 Dec. Trace TR-55 opened 16 Dec, answer due within 48 hours. Customer asked about a refund if lost; no promise made yet."

**Scenario.** *Two days later the customer writes "any news on my trace?"* With the first summary the assistant has to ask for the order number again. With the second it can check TR-55 straight away, and it knows not to say a refund was promised.

## Example 5. What three images cost

Lesson 4's formula, `ceil(w / 28) * ceil(h / 28)` tokens, with the standard tier's limits: a long edge of 1,568 pixels and at most 1,568 tokens per image. The code shrinks each image until it fits, as exercise 3 does.

```python
import math


def tokens(w, h):
    return math.ceil(w / 28) * math.ceil(h / 28)


def standard(w, h, max_edge=1568, max_tokens=1568):
    s = min(1.0, max_edge / max(w, h))
    while tokens(round(w * s), round(h * s)) > max_tokens:
        s *= 0.99
    return round(w * s), round(h * s)


photos = {"receipt photo": (3024, 4032), "label crop": (900, 300), "screenshot": (1170, 2532)}
total = 0
for name, (w, h) in photos.items():
    sw, sh = standard(w, h)
    t = tokens(sw, sh)
    total += t
    print(f"{name:<14} {w}x{h} -> {sw}x{sh}: {t:,} tokens")
print(f"total {total:,} tokens for three images")
```

It prints:

```text
receipt photo  3024x4032 -> 952x1270: 1,564 tokens
label crop     900x300 -> 900x300: 363 tokens
screenshot     1170x2532 -> 725x1568: 1,456 tokens
total 3,383 tokens for three images
```

**Scenario.** *The receipt photo from a 12-megapixel phone becomes 952 × 1270 pixels.* The model sees less than a tenth of the pixels, which is why the small print on a receipt can vanish. The label crop is sent at full size and costs only 363 tokens. A crop of the total on the receipt would do the same for the number that matters.

*What if* the claim has 12 photos, not 3? At about 1,100 tokens each on average, that is over 13,000 tokens before any text. The image plan of exercise 3 keeps the most important photos within a budget.

## Example 6. Keep, summarise or drop: the old tool results of an agent

An agent on step 20 has twenty old tool results. The rule: the last three stay word for word, results that the plan still needs become a short summary with a handle, and the rest become a one-line stub.

```python
# Twenty tool results from an agent run: (step, tokens, still needed by the plan?)
results = [(s, 1800 if s % 3 else 4200, s in (2, 11, 18)) for s in range(1, 21)]
keep_last = 3


def plan(step, tokens, needed, now=20):
    if now - step < keep_last:
        return "keep", tokens                 # recent results stay word for word
    if needed:
        return "summarise", 120               # a short summary with a handle to the full result
    return "drop", 15                         # a one-line stub: "step 7: delivery_stats, see R-07"


totals = {"keep": 0, "summarise": 0, "drop": 0}
before = after = 0
for step, tokens, needed in results:
    action, cost = plan(step, tokens, needed)
    totals[action] += 1
    before += tokens
    after += cost
print("kept", totals["keep"], "| summarised", totals["summarise"], "| dropped to stubs", totals["drop"])
print(f"old results: {before:,} tokens -> {after:,} tokens ({after / before:.0%})")
```

It prints:

```text
kept 3 | summarised 2 | dropped to stubs 15
old results: 50,400 tokens -> 8,265 tokens (16%)
```

**Scenario.** *On step 21 the model wants the full delivery numbers of step 7.* The stub says where they are (`R-07`), so a tool call fetches them just in time, as lesson 3 describes. Nothing was lost; it was moved out of the context.

*What if* you dropped the results of steps 2 and 11, which the plan still needs? The agent would call the same tools again, paying twice, or worse, guess. Decide what to keep by what the next steps need, not only by age.

## Example 7. Bursts, quiet times and the cache

A 6,000-token prefix and a 500-token tail per call, priced as in lesson 2: a 5-minute cache write at 1.25, a 1-hour write at 2.0 and a read at 0.1 of the normal price. Two days with six calls each.

```python
def cost(times, ttl, write, prefix=6000, tail=500, read=0.1):
    last, total = None, 0.0
    for t in times:
        if last is not None and t - last <= ttl:
            total += prefix * read + tail        # read the cached prefix
        else:
            total += prefix * write + tail       # write it (again)
        last = t
    return total


days = {
    "bursts (3 calls, 20 min quiet, 3 calls)": [0, 60, 120, 1320, 1380, 1440],
    "one call every 10 minutes": [0, 600, 1200, 1800, 2400, 3000],
}
for name, times in days.items():
    none = len(times) * 6500
    print(name)
    print(f"  no cache {none:,.0f}   5-minute {cost(times, 300, 1.25):,.0f}   1-hour {cost(times, 3600, 2.0):,.0f}")
```

It prints:

```text
bursts (3 calls, 20 min quiet, 3 calls)
  no cache 39,000   5-minute 20,400   1-hour 18,000
one call every 10 minutes
  no cache 39,000   5-minute 48,000   1-hour 18,000
```

**Scenario.** *The team turned caching on and the bill went up.* The second day shows why: with a call every ten minutes, the 5-minute cache expires between calls, so every call pays the write price, more than no cache at all. The 1-hour cache writes once and reads five times. On the day of bursts both help, and the longer cache wins by a little because the 20-minute gap fits inside an hour.

*What if* the quiet time were two hours? Both caches would start cold after it, and the cheaper write of the 5-minute cache would win. Exercise 6 replays a real log to choose.

## Example 8. Word error rate, and the words that matter

Two machine transcripts of the same sentence from a courier's call. The word error rate counts the substitutions, deletions and insertions needed to fix each one. The last column checks three words the business cares about.

```python
def errors(ref, hyp):
    r, h = ref.lower().split(), hyp.lower().split()
    d = [[i + j if i * j == 0 else 0 for j in range(len(h) + 1)] for i in range(len(r) + 1)]
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i][j] = min(d[i - 1][j - 1] + (r[i - 1] != h[j - 1]), d[i - 1][j] + 1, d[i][j - 1] + 1)
    return d[-1][-1], len(r)


ref = "the parcel for order a 1001 is at the ikeja hub and will reach ogba today"
calls = {
    "phone line": "the parcel for order a 1001 is at the ikoyi hub and will reach ogba today",
    "noisy market": "parcel for order a 101 is at the ikeja hub and will reach oba to day",
}
for name, hyp in calls.items():
    e, n = errors(ref, hyp)
    missed = [w for w in ("1001", "ikeja", "ogba") if w not in hyp.split()]
    print(f"{name:<13} WER {e / n:.0%} ({e} error{'s' if e != 1 else ''} in {n} words), key words missed: {missed or 'none'}")
```

It prints:

```text
phone line    WER 6% (1 error in 16 words), key words missed: ['ikeja']
noisy market  WER 31% (5 errors in 16 words), key words missed: ['1001', 'ogba']
```

**Scenario.** *The phone-line transcript has a WER of 6 percent, which looks excellent.* Its one error turns Ikeja into Ikoyi, another part of Lagos, so a summary would send the rider to the wrong hub. Measure the average, and also the errors on order numbers and place names.

*What if* you fed the noisy transcript straight into the claims summary? The order number would be wrong, and every later step would build on it. Exercise 7 builds the full check.
