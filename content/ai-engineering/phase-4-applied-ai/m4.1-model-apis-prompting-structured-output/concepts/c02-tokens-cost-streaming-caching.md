---
id: c02
title: "Tokens, cost, streaming and prompt caching"
minutes: 60
---

## In plain words

A model reads and writes in small pieces called tokens, a bit like a taxi meter that counts every hundred metres. You pay for every piece you send and every piece you get back, and the pieces it writes cost more than the pieces it reads. Streaming is like a waiter bringing dishes one by one as they are ready, instead of making you wait for the whole table. Caching is like the cook keeping the soup base ready, so the same long start of an order costs less the next time. **Remember: count the tokens, because they are both your bill and your users' waiting time.**

## Concept

You pay for tokens, and your users wait for them. Input tokens (everything you send) are cheaper per token than output tokens (what the model writes), but you usually send far more of them. Two techniques change the picture: **streaming** shows the answer while it is being written, so users see the first words sooner, and **prompt caching** lets the provider reuse the work on a long, unchanged beginning of your prompt, so repeated calls cost less and start faster.

## Deep dive

**Reading usage.** Every response reports its tokens. The names differ: OpenAI's Responses API uses `input_tokens` and `output_tokens`, Chat Completions uses `prompt_tokens` and `completion_tokens`, Anthropic uses `input_tokens` and `output_tokens`. Log them for every call, with the prompt version and the model. You cannot control a cost you do not measure.

**Prices.** Providers list prices in dollars per million tokens, separately for input and output, and they change often. Keep prices in a config file with the date you checked them. A useful habit: compute the cost of a typical request before you build the feature. If the answer is "two cents per message, 50,000 messages a day", that is $1,000 a day.

**Streaming.** Without streaming, the API returns when the whole answer is finished. With streaming, it sends events as tokens are produced. In OpenAI's Responses API you set `stream=True` and read events such as `response.output_text.delta`; Anthropic's Python SDK offers `client.messages.stream(...)` with a `text_stream` of pieces. Streaming does not make the answer finish sooner. It makes the first words arrive sooner, which is what users feel. It also means your code must handle errors in the middle of an answer, and the final usage arrives in the last events.

**Prompt caching.** In Module 3.6 you built a KV cache: the keys and values of the prompt are computed once and reused. Prompt caching keeps that work for a **prefix** your requests share, such as a long system prompt, a document, or tool definitions, so the next request with the same beginning skips it.

- OpenAI caches automatically for prompts of at least 1,024 tokens, and reports the reused part as `cached_tokens`.
- Anthropic caches when you ask with `cache_control`, either once at the top of the request or on specific blocks. Writing to the cache costs 1.25 times the normal input price for the default 5-minute cache, and reading from it 0.1 times. The usage shows `cache_creation_input_tokens` and `cache_read_input_tokens`.
- The match must be **exact from the first token**. Put what never changes first and what changes last. A timestamp at the top of the system prompt breaks the cache on every call.

E02 brings both providers' usage into one form, because one counts cached tokens inside the input and the other beside it.

## Technical example

A 3,000-token system prompt used for 1,000 questions, with example prices and the multipliers above:

```python
# Example prices in dollars per million tokens, made up for the arithmetic.
price_in, price_out = 3.00, 15.00
write, read = 1.25 * price_in, 0.10 * price_in   # one provider's multipliers for a 5-minute cache

calls, system, question, answer = 1000, 3000, 200, 150
no_cache = calls * ((system + question) * price_in + answer * price_out) / 1e6
with_cache = (system * write + (calls - 1) * system * read
              + calls * (question * price_in + answer * price_out)) / 1e6
print(f"without caching: ${no_cache:.2f}")
print(f"with caching:    ${with_cache:.2f}  ({1 - with_cache / no_cache:.0%} less)")
```

It prints:

```text
without caching: $11.85
with caching:    $3.76  (68% less)
```

The saving depends on hits: if calls are more than five minutes apart, the cache expires and you pay the write price again.

Streaming, with both SDKs:

```python
# Needs the internet and OPENAI_API_KEY.
import os
from openai import OpenAI

stream = OpenAI().responses.create(model=os.environ["MODEL"], input="Write two lines about bread.", stream=True)
for event in stream:
    if event.type == "response.output_text.delta":
        print(event.delta, end="", flush=True)
    elif event.type == "response.completed":
        print("\n", event.response.usage)
```

```python
# Needs the internet and ANTHROPIC_API_KEY.
import os
import anthropic

with anthropic.Anthropic().messages.stream(model=os.environ["MODEL"], max_tokens=200,
                                           messages=[{"role": "user", "content": "Write two lines about bread."}]) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)
    print("\n", stream.get_final_message().usage)
```

## Real-life scenario

A legal startup answers questions about a 40-page contract by sending the whole contract with each question. Their bill is high and the first word takes four seconds. What if they had put the contract first, the question last, and turned on caching? Most questions about the same contract arrive within minutes of each other. Cache reads made the contract part of each request far cheaper, and the time to the first word dropped because the long prefix was already computed. They only had to move one line: the date, which had been at the top of the prompt.

## Common mistakes

- Not logging usage per call, so nobody knows which feature costs what.
- Treating streaming as "faster" instead of "earlier first words".
- Putting changing text (dates, user names) before the long fixed part of a prompt.
- Counting cached tokens twice when adding up usage from two providers.
- Keeping prices in code without the date they were checked.

## Check yourself

1. Which number grows on every turn of a chat: input tokens or output tokens? Why?
2. What does streaming improve, and what does it not?
3. What if your system prompt starts with today's date? What happens to caching?
4. A cache write costs 1.25 times the input price and a read 0.1 times. After how many reads does caching pay off?
