---
id: c04
title: Making it fast, and feel fast
minutes: 45
---

## In plain words

Think of a restaurant. Bread that arrives at once makes the wait feel shorter, even if the main dish takes just as long. Cooking the rice and the stew at the same time, instead of one after the other, really does make the meal come sooner. And one trip to the market for everything beats five trips for one thing each. The one thing to remember: show something early, do independent things at the same time, and make fewer trips.

## Concept

Users judge an AI feature by how quickly something useful appears. Two numbers matter: how long until the **first** useful output (time to first token, or the first sign of progress) and how long until the **whole** answer. Different techniques move each one.

OpenAI's latency optimisation guide sums up the options as seven principles, and they apply to any provider:

1. **Process tokens faster**: a faster model, where its quality is enough (lesson 3).
2. **Generate fewer tokens**: shorter replies, less reasoning where it is not needed (lesson 2).
3. **Use fewer input tokens**: less context, and a stable prefix for caching (lesson 2).
4. **Make fewer requests**: combine steps that do not need separate calls.
5. **Parallelise**: run independent work at the same time.
6. **Make your users wait less**: stream, and show progress.
7. **Don't default to an LLM**: use ordinary code when the answer is known.

Notice how many of these are also cost savings. Fewer tokens and smaller models make requests both cheaper and faster. That is why cost and latency are one module.

## Deep dive

**Streaming.** With streaming, the reply arrives token by token, usually over Server-Sent Events. The total time is unchanged, but the user starts reading after the first token instead of after the last one. For chat, this turns a 7-second wait into a 0.6-second wait followed by reading. Two cautions: anything that must check the whole reply before showing it (a moderation filter, an output check from Module 5.5) needs a different design, such as checking sentence by sentence or showing a short "checking" state; and a streamed reply cannot be cached as easily, so store the final text when the stream ends.

**Fewer round trips.** A pipeline of "classify the question, then rewrite it, then retrieve, then answer" makes three model calls in sequence before the answer starts. Often the classification and the rewrite can be one call with a structured output, or the classification can be done by a small fast model or ordinary rules. Every sequential model call adds at least its time to first token.

**Parallelise.** Independent work should run together: retrieval from two indexes, two tool calls the agent asked for at once, guardrail checks alongside the main call. The total becomes the slowest branch instead of the sum. Models that support parallel tool calls return several calls in one step for exactly this reason.

**Speculative work.** Start likely work before you know you need it. Begin retrieval while the user is still typing; start the main answer while a slower safety check runs, and only show it once the check passes. You may throw some work away; you buy time with it.

**Timeouts and fallbacks.** The slowest 1% of provider calls can take ten times the median. A timeout with a fallback (retry once on another region or a faster model, or return a helpful "this is taking longer than usual" state) keeps the tail in check. Set timeouts from the p99 you measured, not a guess.

**Perceived speed.** Show what is happening: "Searching your orders...", "Reading 3 documents...". Progress that is honest and specific makes a wait feel shorter and builds trust. A spinner with no information does neither.

**Measure from the user's side.** Server-side latency misses network time, client rendering and the queue in front of your service. Record time to first visible output and time to complete in the client, and watch their p95 (Module 5.4).

## Technical example

The same four steps run in sequence, then with independent steps in parallel and the answer streamed:

```python
steps = {"classify": 0.6, "retrieve_kb": 0.4, "retrieve_orders": 0.7, "answer_ttft": 0.5, "answer_rest": 5.0}

sequential_total = sum(steps.values())
sequential_first = sequential_total          # nothing is shown until the whole answer is ready

# retrieval from both sources runs at the same time as classification; the answer streams
prep = max(steps["classify"], steps["retrieve_kb"], steps["retrieve_orders"])
parallel_first = prep + steps["answer_ttft"]
parallel_total = parallel_first + steps["answer_rest"]

print(f"sequential, no streaming: first text after {sequential_first:.1f}s, done after {sequential_total:.1f}s")
print(f"parallel and streamed:    first text after {parallel_first:.1f}s, done after {parallel_total:.1f}s")
```

It prints:

```text
sequential, no streaming: first text after 7.2s, done after 7.2s
parallel and streamed:    first text after 1.2s, done after 6.2s
```

The finish time improves by about a second; the time until the user sees something improves almost sixfold.

## Real-life scenario

A bank's internal assistant for branch staff took 11 seconds on average to answer policy questions, and staff stopped using it during busy hours. Tracing (Module 5.4) showed four sequential model calls: a query classifier, a query rewriter, the answer, and a compliance check on the answer. The team merged classification and rewriting into one call on a small model, ran retrieval for both policy libraries in parallel, streamed the answer while the compliance check ran on each paragraph as it arrived, and showed "Checking against policy..." until the check passed. Time to first visible text fell to under 2 seconds, total time to about 6, and use during busy hours doubled.

**What if** they had only switched the answer to a faster model? They would have saved two or three seconds at some cost in quality, and the three sequential calls before it would still have kept staff waiting.

## Common mistakes

- Measuring only total latency, not time to first visible output.
- Sequential model calls that could be merged or run in parallel.
- Streaming text that has not passed a required check.
- No timeout or fallback, so the slowest 1% of calls hang for a minute.
- A blank spinner instead of honest progress.

## Check yourself

1. Which of the seven principles also reduce cost?
2. Why does streaming improve perceived speed but not total time?
3. Your pipeline makes three model calls in sequence before answering. Name two ways to cut that.
4. How would you stream an answer that must pass a content check?
