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
