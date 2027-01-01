---
id: c05
title: "Prompts as code: templates, versions and regression tests"
minutes: 50
---

## In plain words

A prompt is like the recipe card a restaurant gives its cooks. If someone quietly changes "a pinch of salt" to "a spoon of salt", every plate that day tastes different, and nobody knows why. So a good kitchen writes a date and a number on every recipe card, keeps the old cards, and tastes a few test plates before a new card goes to all the cooks. Prompts need the same care: a name, a version, and a small set of test questions that must still come out right. **Remember: treat a prompt change like a code change, with a version and a test.**

## Concept

A prompt is part of your program. Changing one sentence can change thousands of answers, just like changing a line of code. So prompts get the same care as code: they live in files under version control, they are filled in by templates rather than glued together by hand, every call logs which version it used, and a set of regression tests runs before any change goes live.

## Deep dive

**Write prompts well first.** The basics that providers' prompting guides agree on:

- Say who the output is for and what it is used for.
- Be specific about the format, with an example of the output.
- Put long material (documents, data) in clearly marked sections, and the instructions where the model will not lose them.
- Give two or three examples of input and output for tasks with a style or a judgement (few-shot, from GPT-3 in Module 3.8).
- Say what to do when the answer is unknown.

**Templates.** Fill prompts with a template engine, not by adding strings. Python's `string.Template` uses `$name` and raises an error if a value is missing, so a typo never reaches the model. Keep user text in its own clearly marked place in the template, never inside your instructions.

**Versions.** Give every prompt a name and a version, or compute a short hash of its text. Log it with every call, next to the model name and the token counts. When answers change, you can then tell whether the prompt, the model or the input changed.

**Regression tests.** A regression test runs a fixed set of inputs through the prompt and checks properties of the answers:

- the structure (valid JSON, the right fields);
- key values (this message is "billing");
- what must and must not appear ("never promise a refund");
- limits (at most 40 words).

Do not compare whole answers word for word. Models phrase things differently from run to run, and tests that fail on harmless changes teach people to ignore failures.

**Recorded answers.** Calling a model in every test run costs money and gives different answers each time. Many teams record the answers once (sometimes called cassettes) and run the checks on the recordings. When the prompt or model changes, they re-record on purpose, run the checks, and read the differences before accepting them. Phase 5 builds full evaluations on this idea.

## Technical example

Two versions of a prompt, each with a short hash that the logs can record:

```python
import hashlib
from string import Template

PROMPTS = {
    "ticket-v3": "Classify the message. Reply with JSON: category, urgency.\nMessage: $message",
    "ticket-v4": "Classify the message. Reply only with JSON with category and urgency.\nMessage: $message",
}


def prompt_id(name):
    return f"{name}@{hashlib.sha256(PROMPTS[name].encode()).hexdigest()[:8]}"


for name in PROMPTS:
    print(prompt_id(name), "->", Template(PROMPTS[name]).substitute(message="I was charged twice").splitlines()[0])
```

It prints:

```text
ticket-v3@7927a0fb -> Classify the message. Reply with JSON: category, urgency.
ticket-v4@97df3543 -> Classify the message. Reply only with JSON with category and urgency.
```

A one-word change gives a new id, so the logs show which answers came from which version.

## Real-life scenario

A health-insurance chatbot's prompt is edited directly in production to sound friendlier. Within a day it starts telling users that claims "will definitely be approved". What if the prompt had lived in the repository, with ten regression tests including "never promises approval"? The change would have failed that test in the pull request, before any user saw it. After the incident, the team adds the test, moves the prompt into code review, and logs the prompt id with every answer.

## Common mistakes

- Editing prompts in a dashboard with no history or tests.
- Building prompts by joining strings, so a missing value becomes "None" or an empty gap.
- Tests that compare whole answers word for word.
- Logging the answer but not the prompt version and model.
- Putting user text inside the instructions part of the prompt.

## Check yourself

1. Why does `string.Template` raise an error for a missing value, and why is that good?
2. What do you log with every call to make answers traceable?
3. What if a test compares the full text of the answer? What happens over time?
4. Write two assertions for a prompt that summarises customer messages in at most 30 words.
