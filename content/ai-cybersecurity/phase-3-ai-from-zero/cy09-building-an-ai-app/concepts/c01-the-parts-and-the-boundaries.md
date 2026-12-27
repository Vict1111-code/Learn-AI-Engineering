---
id: c01
title: The parts of an AI app, and where you cannot trust it
minutes: 50
---

## Concept

An "AI app" sounds like one thing, but it is really a small machine with a model bolted in the middle. Around that model sits the part you actually write, and the part that decides whether the whole thing is safe. If you can name the parts and see where untrusted text enters, you can build it well. If you cannot, you are trusting a black box with your users' data and your own systems.

The parts are always the same:

- **The model.** Takes text in, gives text out. It does not run your code, hold your database, or know what is true. It predicts text.
- **The prompt.** The text you send the model: your instructions, plus whatever context you add.
- **Retrieval.** The step that fetches relevant documents and adds them to the prompt, so the model can answer about your data.
- **Tools.** Functions you let the model ask you to run: look up an order, send an email, query a database. This is where a model stops talking and starts *acting*.
- **The loop.** The glue: take the user's message, retrieve, build the prompt, call the model, maybe run a tool it asked for, feed the result back, repeat.

## Deep dive

The security of the whole app is a question about **trust boundaries**: the arrows where text you do not control crosses into a place that has power. Draw the app as boxes and arrows, and mark every arrow carrying text from outside. There are three big ones.

- **The user's message** enters the prompt. The user may be an attacker.
- **Retrieved documents** enter the prompt. They were written by whoever wrote them, which in an indirect prompt-injection attack is the attacker (a poisoned web page, a crafted email).
- **The model's output** enters the loop, and from there may reach a tool. The model is, for this purpose, an untrusted source too, because the first two arrows can steer it.

Everything in this module hangs on those three arrows. Lesson 2 is about the retrieval arrow, lesson 3 about keeping the user and document arrows out of your instructions, lessons 4 and 5 about the output-to-tool arrow, and lesson 6 about seeing all of them while the app runs.

The one principle that ties them together, from the very first module of this course: **least privilege.** The model should have the smallest set of tools, the narrowest data, and the least power to act on its own that the job allows. Then, when something crosses a boundary and steers the model, the blast radius is small.

## Technical example

The loop, with no model and no magic, so the shape is clear. Each step is labelled with whether its text is trusted. It runs and prints the flow.

```python
def handle(user_message, retrieve, build_prompt, call_model, run_tool):
    docs = retrieve(user_message)            # UNTRUSTED: documents from outside
    prompt = build_prompt(user_message, docs)  # UNTRUSTED user text + docs, kept separate
    output = call_model(prompt)              # UNTRUSTED: the model can be steered
    if output.get("tool"):
        return run_tool(output["tool"], output.get("args", {}))   # the dangerous arrow
    return output["text"]

# stand-ins, so we can see the flow without a real model
log = []
result = handle(
    "What is my order status?",
    retrieve=lambda q: (log.append("retrieved 2 docs"), ["doc1", "doc2"])[1],
    build_prompt=lambda u, d: (log.append("built prompt"), {"sys": "help", "user": u, "docs": d})[1],
    call_model=lambda p: (log.append("model answered"), {"text": "Your order ships Friday."})[1],
    run_tool=lambda name, args: "TOOL",
)
print(result)
for line in log:
    print("-", line)
```

It prints:

```text
Your order ships Friday.
- retrieved 2 docs
- built prompt
- model answered
```

No tool was asked for, so the dangerous arrow was never taken. Every other lesson makes one of these steps safe. The project assembles the whole loop with the walls in place.

## Real-life scenario

A team adds "ask our docs" to their support site. The first version pastes the user's question and the top documents straight into one prompt and wires the model to a "refund" tool with no checks. It demos beautifully. Within days, a user pastes a message that, read as an instruction, tells the model to issue a refund, and the model, holding the refund tool, does.

*What if the team had drawn the boxes first and marked the arrows?* They would have seen three untrusted inputs reaching a prompt that reached a powerful tool, and known to put a wall on each before launch, not after the incident.

*What if the model had simply had no refund tool, only a "draft a refund for a human to approve" tool?* The worst case becomes a drafted refund a person checks, and the app is useful without being dangerous.

## Common mistakes

- Treating "the AI app" as one box, so the trust boundaries are invisible.
- Forgetting that retrieved documents are written by outsiders and enter the prompt.
- Treating the model's output as trusted because it came from "our model".
- Giving the model powerful tools because it is convenient, not because the job needs them.
- Launching before drawing the arrows where untrusted text enters.

## Check yourself

1. Name the five parts of an AI app and what each does, in a few words.
2. What is a trust boundary, and what are the three big ones in an AI app?
3. Why is the model's own output treated as untrusted?
4. State least privilege as it applies to an AI app's tools and data.
5. Why does drawing the boxes and arrows before building change what you build?

## Sources

Composed from Anthropic's "Building effective agents", the OWASP Top 10 for Large Language Model Applications, and Andrej Karpathy's "Intro to Large Language Models".
