---
id: c01
title: From commit to production
minutes: 45
---

## In plain words

Think of a bakery that sells bread to the whole street. Every new recipe goes through the same steps: a taster checks it, one batch is baked, a few customers try it, and only then does every shop shelf get it. Nobody skips the taster because they are in a hurry, and nobody bakes a second, different batch for the shelves. A CI/CD pipeline is that routine for software: the same checks, in the same order, every time. The thing to remember: a check only protects you if the next step has to wait for it.

## Concept

**Continuous integration (CI)** means every change is built and tested automatically when it is proposed. **Continuous delivery (CD)** means every change that passes can be released to production by the same automated path, with little or no manual work. Together they replace "an engineer builds it on their laptop and copies it to the server" with a pipeline that does the same steps, in the same order, every time.

A pipeline for an AI service usually looks like this:

1. **Checks on every pull request**: linting, unit tests, and the eval gate from Project 5, which compares the candidate's quality with the current release.
2. **Build once**: after merge, build a container image, tag it with the version and the commit, scan it, and push it to a registry.
3. **Deploy to staging**: run that exact image in an environment like production, then run smoke tests (a few real requests that must succeed).
4. **Deploy to production gradually**: a canary first (lesson 3), with automatic rollback if it hurts users, then everyone.

Three ideas hold it together. **Build once, promote the same artefact**: staging and production run the identical image, identified by its tag or digest, so what you tested is what you ship. **Configuration lives outside the image**: the same image gets different settings (database address, model name, feature flags) from the environment. **Every step that protects you must be in the path**: if the deploy does not depend on the eval gate, the eval gate protects nothing (exercise 4).

## Deep dive

**What is "the release" in an AI service?** More than code. A change in any of these can change answers:

- the application code and its dependencies;
- the prompt templates and their version;
- the model name and version, at the provider or your own server (Module 6.3);
- the retrieval index and the embedding model that built it;
- configuration: temperature, max tokens, top_k, routing thresholds (Module 6.2).

Each needs a version and a place in the pipeline. Prompts and configuration often change more often than code; many teams release them through feature flags (exercise 3) or a prompt registry, but they still pass the eval gate first.

**Environments.** Development (your machine), staging (production-like, with test data), production. Staging should be as close to production as you can afford: same image, same kind of database, same model provider, a copy of the index. Differences between staging and production are where surprises hide.

**Fast feedback.** Developers wait for CI. Put quick checks first and run independent jobs in parallel; keep the slow eval gate to the cases that matter for the change, or run a small sample on pull requests and the full set before release. A pipeline that takes an hour gets skipped.

**Manual approvals, used sparingly.** A human approval before production is useful for risky changes and regulated products. It is not a substitute for automated checks; an approver clicking "yes" on a change they cannot evaluate adds delay, not safety.

**Smoke tests.** After each deploy, send a handful of real requests through the public entry point: health check, one answer with retrieval, one tool call. They catch the problems unit tests cannot: a missing environment variable, a wrong secret, a network rule.

## Technical example

Which jobs a failure stops, and how long the pipeline takes, for a typical AI service:

```python
pipeline = {"lint": [], "test": [], "eval-gate": ["test"], "build": ["lint", "test"],
            "deploy-staging": ["build", "eval-gate"], "smoke": ["deploy-staging"], "deploy-production": ["smoke"]}
minutes = {"lint": 1, "test": 6, "eval-gate": 12, "build": 4, "deploy-staging": 3, "smoke": 1.5, "deploy-production": 5}

finish, result = {}, {}
order = ["lint", "test", "eval-gate", "build", "deploy-staging", "smoke", "deploy-production"]
for job in order:
    finish[job] = max((finish[n] for n in pipeline[job]), default=0) + minutes[job]
    needs_ok = all(result[n] == "success" for n in pipeline[job])
    result[job] = ("failure" if job == "eval-gate" else "success") if needs_ok else "skipped"
print(f"pipeline takes {max(finish.values())} minutes; the eval gate is on the longest path")
print({job: result[job] for job in order})
```

It prints:

```text
pipeline takes 27.5 minutes; the eval gate is on the longest path
{'lint': 'success', 'test': 'success', 'eval-gate': 'failure', 'build': 'success', 'deploy-staging': 'skipped', 'smoke': 'skipped', 'deploy-production': 'skipped'}
```

The eval gate fails, so staging, smoke tests and production are all skipped, while the image is still built. Shortening the eval gate would shorten the whole pipeline; shortening the build would not.

## Real-life scenario

A team's chatbot had an eval gate in CI, and they were proud of it. Then a prompt change that failed the gate reached production anyway. The deploy job had been written to wait for the build, and the build only for the unit tests; the eval gate ran alongside, its red cross visible but blocking nothing. Fixing it was one line: the deploy job now needs the eval gate. They also added a check to their repository that fails if any deploy job does not depend on it.

**What if** they had drawn the pipeline as a graph of needs when they first wrote it? The missing edge from the eval gate to the deploy would have been obvious on paper.

## Common mistakes

- Building a new image for production instead of promoting the one tested in staging.
- Baking configuration or secrets into the image.
- A safety check that runs but blocks nothing, because later jobs do not depend on it.
- Treating prompts, model versions and indexes as "not code" and changing them outside the pipeline.
- A pipeline so slow that people find ways around it.

## Check yourself

1. Why should staging and production run the same image?
2. List five things in an AI service whose change can change answers.
3. Your pipeline takes 45 minutes. How would you find what to shorten?
4. What can a smoke test catch that unit tests cannot?
