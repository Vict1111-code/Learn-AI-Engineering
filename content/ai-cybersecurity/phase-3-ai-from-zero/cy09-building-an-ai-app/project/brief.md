# Project: The safe skeleton

## The real problem

Most AI apps are built model-first: wire a model to some tools, paste the user's text and the documents into a prompt, ship it, and discover the trust boundaries during the incident. This project builds one the other way round, boundary-first. You assemble the whole skeleton of a document-and-tool chatbot, with no real model in the loop, so that what you are graded on is exactly the part that keeps it safe: retrieval that treats documents as untrusted, a prompt that keeps instructions and data apart, a tool gate with an allow-list and schema, a rule that holds risky actions for a human, and a log that lets you see what the app did.

You do not need an API key or a model. A stand-in "model" that returns a fixed tool request is enough, because the security lives in everything around the model.

## What you build

A folder `cy09-skeleton` in your solutions repo, with:

```text
retrieve.py      chunk(text, size, overlap) and retrieve(query, chunks, k)   (lessons 2)
prompt.py        build_prompt(system, user_message, documents)               (lesson 3)
tools.py         an allow-list, a schema per tool, validate(args, schema), and dispatch(...)  (lesson 4)
policy.py        decide(tool, allowed, risky) and parse_action(output, allowed)  (lessons 4-5)
audit.py         audit(user, tool, args, decision, outcome), secrets redacted  (lesson 6)
app.py           the loop: tie the pieces together for one request, with no real model
BOUNDARIES.md    the write-up (see below)
```

`app.py` runs one request end to end against a fake model:

1. retrieve chunks for the user's question (treat them as untrusted),
2. build the prompt with the parts kept apart,
3. ask the fake model (a function you write that returns a JSON tool request),
4. `parse_action` the output against the allow-list,
5. `decide` whether it is auto, needs-a-human, or refuse,
6. run it through `dispatch` only if auto, otherwise queue it for a human,
7. write an `audit` record either way.

`BOUNDARIES.md` must, in plain language:

1. Draw the app as boxes and arrows, and mark the three untrusted inputs.
2. For each, say which wall in your code handles it.
3. Show one example where a poisoned document or a steered output is stopped, and name the wall that stops it.
4. Name the tools your app grants and why each is as narrow as it is (least privilege).
5. Say which actions need a human and why that is the control that holds last.
6. Show one audit record and point out the redacted secret.

## How to work

Build the pieces from your exercises, wire them in `app.py`, then write `BOUNDARIES.md` last. Make the fake model return, at least once, a tool request that should be refused (a tool not on the allow-list) and once a risky one that should wait for a human, so your write-up has something real to show.

## Check yourself before you submit

Run `files/self_check.py` on your folder. It is not a grader; it catches the obvious misses: a file missing, `BOUNDARIES.md` that never mentions the untrusted inputs or a human, an audit helper that leaves a secret in. Green is the floor.

**Note.** No real credentials anywhere. The fake model and synthetic documents are the point; keep real keys and real personal data out of the project.
