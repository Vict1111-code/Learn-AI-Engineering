---
id: c05
title: Versioning everything in an AI release
minutes: 40
---

## In plain words

When a customer at a pharmacy says "last week's medicine made me sick", the pharmacist looks up the batch number on the box. It tells them the factory, the date and the ingredients, so they can find the problem and pull that batch back. An AI answer is made of many parts: the code, the prompt, the model, the search index and the settings. Each part needs its own batch number, and you write down which numbers were live at each time. The thing to remember: if a part can change an answer, it needs a version.

## Concept

When a customer reports a bad answer from last Tuesday, you need to know exactly what produced it: which code, which prompt, which model, which index, which settings. When a release goes wrong, you need to put all of those back as they were. Both depend on every part of the release having a version, and on recording which versions were live when.

For an AI service, "everything" means:

| Part | How to version it |
|---|---|
| Code and dependencies | A semantic version and the commit; an image tag such as `v2.4.0-9f2c1d9`; a lock file |
| Container image | The tag, and the digest it resolved to |
| Prompts | A version id per template (`refund-v8`), stored with the code or in a prompt registry |
| Model | The provider's pinned model version (a dated snapshot rather than a moving alias), or your own weights by checksum |
| Retrieval index | The embedding model, the chunking settings and the source snapshot, as one index version |
| Configuration | Temperature, max tokens, top_k, routing thresholds, flags: versioned files or a config service with history |

## Deep dive

**Semantic versions and commit messages.** Semantic Versioning gives a version three numbers: MAJOR for breaking changes, MINOR for compatible new features, PATCH for compatible fixes. The Conventional Commits convention maps commit messages onto it: `fix:` means a patch, `feat:` a minor release, and `!` or a `BREAKING CHANGE:` footer a major one. With both in place, the next version can be computed rather than argued about (exercise 2), and a changelog can be generated from the messages. For a service that only your own apps call, the version mostly helps people talk about releases; for an API others build on, it is a promise about compatibility.

**Images: tags and digests.** Tag every image with its version and commit. Never deploy `latest`: two servers could run different images under the same name, and "the previous version" would mean nothing. Record the digest that the tag resolved to at deploy time; it is the exact identity of what ran.

**Model versions.** Providers often offer both a moving alias (always the newest model of a family) and dated, fixed versions. In production, use the fixed one, so the model only changes when you change it, through your eval gate. Watch the provider's deprecation notices and plan upgrades as releases. For your own models (Module 6.3), store the weights with a checksum and record which quantization and engine version served them.

**Prompts as versioned artefacts.** Give each prompt template an id and version, keep it in version control (or a registry with history), and record the version on every model call (Module 5.4 put it on every trace). Then "thumbs-down rate by prompt version" is a query, and rolling back a prompt is a config change.

**Indexes.** An index is built from source documents, by a chunker with settings, with an embedding model. Change any of them and retrieval changes. Give each build a version, keep the previous index until the new one has passed its evals and a canary, and switch by configuration.

**The release record.** For every deploy, store: time, environment, image digest, prompt versions, model versions, index version, config version, who or what approved it, and the eval gate's report. Make it queryable. When something goes wrong at 14:00, the first question is "what changed at 13:55?", and the release record answers it.

**Compatibility for rollback.** Each piece must work with the previous version of the others, at least for one release: the old code with the new database schema (lesson 3's expand and contract), the new prompt with the old index, and so on. Change one major thing at a time where you can; a release that changes the model, the prompt and the index together cannot tell you which one caused a regression.

## Technical example

Find what changed between two release records, so the first question in an incident has an answer:

```python
releases = [
    {"time": "2027-01-06 09:10", "image": "v2.3.1-4be80c2", "prompt": "refund-v7", "model": "large-2026-11-04",
     "index": "kb-2026-12", "config": "c41"},
    {"time": "2027-01-06 13:55", "image": "v2.4.0-9f2c1d9", "prompt": "refund-v8", "model": "large-2026-11-04",
     "index": "kb-2026-12", "config": "c42"},
]

def changed(before, after):
    return {k: (before[k], after[k]) for k in before if k != "time" and before[k] != after[k]}

def live_at(time):
    return max((r for r in releases if r["time"] <= time), key=lambda r: r["time"])

incident = "2027-01-06 14:20"
now = live_at(incident)
previous = releases[releases.index(now) - 1]
print("live at", incident, "->", now["image"], "since", now["time"])
for part, (old, new) in changed(previous, now).items():
    print(f"  {part}: {old} -> {new}")
```

It prints:

```text
live at 2027-01-06 14:20 -> v2.4.0-9f2c1d9 since 2027-01-06 13:55
  image: v2.3.1-4be80c2 -> v2.4.0-9f2c1d9
  prompt: refund-v7 -> refund-v8
  config: c41 -> c42
```

Three things changed at 13:55: the code, a prompt and the configuration. The model and the index did not, so they can be ruled out first.

## Real-life scenario

A support assistant's quality dropped one morning and nobody had deployed anything. After hours of searching, the team found the cause: their code called the provider's moving model alias, and the provider had pointed it at a new model overnight. The new model was not worse in general, but it ignored one of their formatting instructions, and their downstream parser failed on a third of replies. They switched to a pinned model version, added the model version to the release record and the traces, and from then on ran the eval gate before every model upgrade.

**What if** the model version had been on every trace from the start? The dashboard would have shown the quality drop starting at the exact minute the model version changed, and the diagnosis would have taken five minutes.

## Common mistakes

- Deploying `latest`, or tags that are reused.
- Using a provider's moving model alias in production.
- Prompts edited in a dashboard with no version or history.
- Rebuilding an index in place, with no way back to the old one.
- No release record, so "what changed?" takes hours.
- Changing the model, prompt and index in one release.

## Check yourself

1. Which commit messages lead to a minor release under Conventional Commits?
2. Why record the image digest as well as the tag?
3. What should be recorded on every model call so that a bad answer can be traced back?
4. Plan a release that changes both the prompt and the index. How would you split it?
