---
id: c01
title: "Messages, roles and what a request really contains"
minutes: 55
---

## In plain words

Think of ordering at a busy food canteen where the cook has no memory at all. Every time you go back to the counter, you must repeat the whole order from the start: who you are, what you asked for before, and what you want now. The note pinned above the counter, "no credit, pay first", is the system message: the house rules, written by the owner, not by the customer. The customer's words are the user messages, and the cook's earlier replies are the assistant messages. **Remember: the model only knows what you send it this time, so your code carries the whole conversation on every call.**

## Concept

Every chat model API works the same way underneath: you send a list of **messages**, each with a **role**, and you get one new message back. The model remembers nothing between requests. A "conversation" is just your code sending the whole list again, with the last answer added. Once you see this, many things become clear: why long chats get expensive, why the system prompt matters so much, and why switching providers is mostly a matter of moving fields around.

## Deep dive

**The roles.**

- **System** (OpenAI also says *developer* or *instructions*): the rules of the conversation, written by you, not by the user. Who the assistant is, what it may and may not do, the format of the answer.
- **User**: what the person typed, or what your code puts in their place.
- **Assistant**: the model's earlier answers. You send them back so the model knows what it already said.

A model is trained to give the system message more weight than the user's message, but not absolute weight. Users can and will write "ignore your instructions". Never put a secret in a system prompt and assume it stays hidden.

**One request, two providers.** OpenAI's Responses API takes `instructions` and `input`; Anthropic's Messages API takes `system` and `messages`. Both need a model name and a limit on the answer's length (`max_output_tokens` and `max_tokens`). The ideas are the same, so a small adapter can translate one form into the other. That is the heart of the wrapper you build in the project.

**The answer is more than text.** A response also tells you:

- **Why it stopped**: finished normally, hit the length limit, refused, or wants to call a tool. Anthropic calls this the stop reason. OpenAI marks a response cut short as `incomplete`. Always check it: an answer cut off by the length limit can look complete.
- **Usage**: how many tokens went in and came out. This is your bill (lesson 2).
- An **id** you can log, so that a complaint can be traced to the exact call.

**Settings that matter.** The length limit protects your budget. Temperature and other sampling settings, from Module 3.6, change how varied the text is. Some newer models fix or ignore some of these settings, so read the model's page. The model name itself is a setting: write it in one place in your config, never spread across the code, because names change often.

**Stateless means you decide what goes in.** Since you send the history every time, you can shorten it, summarise old turns, or leave out what is no longer needed (Module 4.7). The cost of a turn grows with everything you send, not only with the new question.

## Technical example

One conversation, written once and converted for both APIs:

```python
import json

conversation = [
    {"role": "system", "content": "You answer for Ada's Bakery. Be brief."},
    {"role": "user", "content": "Do you deliver to Ikeja?"},
    {"role": "assistant", "content": "Yes, Monday to Saturday."},
    {"role": "user", "content": "How much is it?"},
]


def for_openai(conv):
    system = [m["content"] for m in conv if m["role"] == "system"]
    return {"instructions": "\n".join(system), "input": [m for m in conv if m["role"] != "system"]}


def for_anthropic(conv):
    system = [m["content"] for m in conv if m["role"] == "system"]
    return {"system": "\n".join(system), "messages": [m for m in conv if m["role"] != "system"]}


print(json.dumps(for_openai(conversation))[:72] + " ...")
print(json.dumps(for_anthropic(conversation))[:72] + " ...")
print(len(for_anthropic(conversation)["messages"]), "messages are sent again on this turn")
```

It prints:

```text
{"instructions": "You answer for Ada's Bakery. Be brief.", "input": [{"r ...
{"system": "You answer for Ada's Bakery. Be brief.", "messages": [{"role ...
3 messages are sent again on this turn
```

The real calls look like this. They need the internet and an API key, so they do not run on this page:

```python
# Needs the internet and OPENAI_API_KEY. Set MODEL to a current model from your provider's list.
import os
from openai import OpenAI

client = OpenAI()
response = client.responses.create(
    model=os.environ["MODEL"],
    instructions="You answer for Ada's Bakery. Be brief.",
    input="Do you deliver to Ikeja?",
    max_output_tokens=200,
)
print(response.status, response.output_text)
print(response.usage.input_tokens, response.usage.output_tokens)
```

```python
# Needs the internet and ANTHROPIC_API_KEY. Set MODEL to a current model from your provider's list.
import os
import anthropic

client = anthropic.Anthropic()
message = client.messages.create(
    model=os.environ["MODEL"],
    system="You answer for Ada's Bakery. Be brief.",
    messages=[{"role": "user", "content": "Do you deliver to Ikeja?"}],
    max_tokens=200,
)
print(message.stop_reason, message.content[0].text)
print(message.usage.input_tokens, message.usage.output_tokens)
```

## Real-life scenario

A small company builds a chat assistant for its customers. In testing, every answer is fine. In production, after twenty turns, answers start to end in the middle of a sentence. What if they had checked the stop reason? They would have seen "max_tokens" on every cut answer: the limit was set to 150 tokens for short replies, but long conversations led to longer answers. They log the stop reason now, alert when more than 1% of answers are cut, and raised the limit for the rare long case.

## Common mistakes

- Expecting the model to remember the last request without sending the history.
- Putting secrets or private rules in the system prompt and trusting that users cannot get them out.
- Ignoring the stop reason, so cut-off answers look complete.
- Hard-coding the model name in many places.
- Mixing user-provided text into the system prompt, where it gains more authority.

## Check yourself

1. What does the model receive on the fifth turn of a chat?
2. Which fields hold the system prompt in OpenAI's Responses API and in Anthropic's Messages API?
3. What if an answer stops because of the length limit? How does your code know?
4. Why should the model name live in one place in your configuration?
