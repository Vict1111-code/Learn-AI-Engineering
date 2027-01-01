---
id: c03
title: "Long conversations and long tasks: compaction, notes and loading just in time"
minutes: 60
---

## In plain words

A long meeting fills a notebook quickly. If you tear out the first pages to make room, you lose what the client asked for at the start. Better to write a short summary of the old pages, keep a separate list of the key facts and promises, and send a colleague off to handle a side question and report back in one line. You can also write "see file 12" instead of copying the file in. The one thing to remember: when space runs out, shrink the past on purpose and keep the facts that the next answer needs.

## Concept

A conversation or an agent run that goes on long enough will outgrow any budget. Cutting the oldest messages is the simplest answer and often the wrong one, because the oldest messages are frequently where the user said what they wanted. Anthropic's context engineering guide names three techniques for long work, and you will use all three:

1. **Compaction**: when the context nears its limit, replace older parts with a shorter version and carry on.
2. **Structured notes**: the system writes down what matters (facts, decisions, a to-do list) outside the context window and puts the notes back in when needed.
3. **Sub-agents**: a focused piece of work runs in its own clean context and returns only a short result.

A fourth idea sits under all of them: **load just in time**. Keep a light reference (a file path, a record id, a URL, a saved query) in the context and fetch the full content only when the model asks for it.

## Deep dive

**Clearing tool results.** The lightest compaction is to replace old tool results with a stub once they have been used: "get_order A-1001 returned 2.1 KB (status shipped, ETA 14 Dec); full result stored as r7". The model keeps the gist and a handle; if it needs the details again it can call a tool to read `r7`. Tool results are often most of an agent's context, so this alone can halve it.

**Summarising history.** When the conversation itself is too long, summarise the older turns into a short block and keep the recent turns word for word. Three rules make this safe:

- **Keep the recent turns verbatim.** The last few exchanges are what the next reply depends on most.
- **Summarise for recall first.** A summary that drops the order number or the promise you made is worse than a long one. Tune it to keep every fact, decision and open question, and only then make it shorter. Test it: ask questions whose answers were only in the summarised part.
- **Never split a pair.** A tool call and its result, or a question and its answer, are kept or summarised together. Most provider APIs reject a tool result whose call is missing.

Summaries are written by a model, so they can be wrong. Keep the full transcript in your own storage, and log which turns each summary replaced, so a mistake can be traced.

**Structured notes.** Instead of hoping the summary keeps everything, have the system keep explicit notes as it goes: the customer's name and order number, what they asked, what was promised, what is still open. Store them outside the conversation (a database row, a `NOTES.md` file for a coding agent, the task state of Module 4.5) and place them near the top of each prompt in a labelled section. Notes survive compaction because they are not part of the history being compacted.

**Just-in-time loading.** Do not preload everything the model might need. Give it what it needs to find things: a list of document titles with ids, a folder structure, a table schema, and tools to read a document, a file or a query result. Coding agents work this way: a short project file is loaded up front, and files are opened with search tools when needed. The trade-off is speed: each lookup is another step. A good default is a hybrid: load the small things that are almost always needed, fetch the rest on demand.

**Sub-agents for context, not for fashion.** When a sub-task needs to read a lot (search 40 tickets, scan a long log), run it in a separate call or agent with its own context and ask for a compact result, often a thousand or two tokens, with sources. The main context sees the result, not the 40 tickets. Module 4.5 covered when this pays off; here the point is that it is a context-management tool.

**Measure what you lose.** Every technique drops something. Build a small test set of long conversations with questions about early details ("what was the order number?", "what did we promise on Monday?") and check the answers before and after you change your compaction.

## Technical example

Compacting a conversation: keep the last turns verbatim, summarise the rest, and never split a tool call from its result:

```python
history = [
    {"role": "user", "text": "My order A-1001 hasn't arrived."},
    {"role": "assistant", "text": "Let me check.", "tool_call": "t1"},
    {"role": "tool", "text": "A-1001: shipped 10 Dec, courier GIG, ETA 14 Dec", "result_of": "t1"},
    {"role": "assistant", "text": "It shipped on 10 Dec and should arrive by 14 Dec."},
    {"role": "user", "text": "Today is the 16th."},
    {"role": "assistant", "text": "Sorry. Let me open a trace.", "tool_call": "t2"},
    {"role": "tool", "text": "trace TR-55 opened", "result_of": "t2"},
    {"role": "assistant", "text": "I opened trace TR-55. You'll hear within 48 hours."},
    {"role": "user", "text": "Can I get a refund if it's lost?"},
]

def compact(history, keep_last, summarise):
    cut = len(history) - keep_last
    while cut > 0 and history[cut].get("role") == "tool":     # don't keep a result without its call
        cut -= 1
    old, recent = history[:cut], history[cut:]
    if not old:
        return history
    return [{"role": "summary", "text": summarise(old)}] + recent

def fake_summary(turns):
    facts = [t["text"] for t in turns if t["role"] == "tool"]
    return f"{len(turns)} earlier turns. Facts: " + "; ".join(facts)

for turn in compact(history, keep_last=3, summarise=fake_summary):
    print(turn["role"], "|", turn["text"])
```

It prints:

```text
summary | 5 earlier turns. Facts: A-1001: shipped 10 Dec, courier GIG, ETA 14 Dec
assistant | Sorry. Let me open a trace.
tool | trace TR-55 opened
assistant | I opened trace TR-55. You'll hear within 48 hours.
user | Can I get a refund if it's lost?
```

We asked to keep the last 3 turns, but the third-from-last turn is a tool result. Keeping it without the call that produced it would break the conversation, so the cut moved back one turn and 4 turns were kept. A real summariser is a model call with instructions such as "keep every id, date, amount, promise and open question"; the fake one here only keeps the tool facts, which is exactly the kind of summary that loses the customer's complaint.

## Real-life scenario

A coding agent works on a large repository for two hours. Around the ninetieth step it starts editing a file it already fixed, because the earlier fix scrolled out of its context. The team makes three changes: old tool results are cleared to one-line stubs with handles, the agent keeps a `NOTES.md` with a checklist of what is done and what is next and re-reads it after every compaction, and file contents are no longer preloaded but opened with a search tool when needed. Runs get cheaper and the agent stops redoing work.

**What if** they had only summarised the history? The summary might well have said "fixed the parser", but not which file, which test proved it or what was left. Notes written for the purpose keep exactly that.

## Common mistakes

- Dropping the oldest turns, which often hold the user's goal.
- Summaries tuned to be short instead of complete.
- Splitting a tool call from its result.
- Preloading every document "in case", instead of giving the model a list and a way to open them.
- No test that asks about early details after compaction.

## Check yourself

1. Name the three long-task techniques from Anthropic's guide and say what each keeps out of the context.
2. Why is clearing old tool results usually the first thing to try?
3. What must a compaction never split?
4. When is just-in-time loading worse than preloading?
