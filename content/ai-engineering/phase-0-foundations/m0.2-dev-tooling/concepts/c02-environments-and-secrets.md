---
id: c02
title: Environments, dependencies and secrets
minutes: 35
---

## In plain words

A recipe that says "some flour" fails in another kitchen. A recipe that says "500 grams of this brand" works anywhere. A virtual environment is a separate kitchen for each project, and the pinned requirements file is the exact shopping list. Secrets, like the code of the shop's safe, are never written in the recipe book that everybody copies; each kitchen keeps its own card, and the recipe reads it when needed. The one thing to remember: write down every version, and never write a secret into the code.

## Concept

"It works on my machine" is the most expensive sentence in software. It usually means the code depends on something that is not written down: a library version, a Python version, an environment variable, a file that only exists on one laptop. **Reproducibility** is the habit of writing all of that down so that anyone, including you in six months, can recreate the same setup.

Two tools do the heavy lifting. A **virtual environment** gives each project its own set of installed packages. A **dependency file** (`requirements.txt`, or `pyproject.toml` with a lock file) records exactly which versions to install. **Secrets** (API keys, database passwords) are the exception: they are configuration, not code, and they must never be stored in the repository.

## Deep dive

**Virtual environments.** `python -m venv .venv` creates a private folder with its own Python and its own site-packages. Activate it, then `pip install` puts packages only there. Without it, projects share one global set of packages and an upgrade for project A silently breaks project B. Add `.venv/` to `.gitignore`.

**Pinning.** `pip install requests` installs whatever is newest today. Six months later a new major version may behave differently. Pinning (`requests==2.32.3`) or at least bounding (`requests>=2.32,<3`) turns "newest" into "known". For applications, pin everything, including indirect dependencies, with a lock file or `pip freeze`. For libraries, use ranges so users are not over-constrained.

**Configuration through environment variables.** The standard approach (the "twelve-factor" style) is: the code reads `os.environ["ANTHROPIC_API_KEY"]`; the value is supplied by the environment. Locally you may keep values in a `.env` file loaded at start-up. In production they come from the host's secret manager. Commit a `.env.example` that lists every variable name with fake values, so a new developer knows what to set.

**Failing loudly.** If a required variable is missing, stop at start-up with a clear message, not after the first user request. Never log the value of a secret, and never print full request headers, which contain tokens.

**What a leak looks like.** Keys in the repository history, keys in screenshots or chat messages, keys inside a Docker image layer, keys in front-end JavaScript (anything sent to the browser is public). Automated scanners look for well-known key formats, which is why the exercise in this module has you write a small scanner.

## Technical example

```python
import os, sys

def require(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        sys.exit(f"Missing required setting {name}. Copy .env.example to .env and fill it in.")
    return value

API_KEY = require("ANTHROPIC_API_KEY")   # read once, at start-up
```

```text
# .env.example  (committed)          # .env  (NOT committed)
ANTHROPIC_API_KEY=your_key_here      ANTHROPIC_API_KEY=<the real value>
```

## Real-life scenario

A student project uses a paid AI API. The key is pasted into `app.py` "just for testing" and pushed to a public repository. Within the hour the key is used by strangers and the monthly spending cap is hit; the student's own app stops working and the provider disables the key.

*What would have prevented it?* Reading the key from the environment, `.env` in `.gitignore`, a spending cap on the key, and a pre-commit secret scan that rejects the commit. Each is cheap; together they make this incident nearly impossible.

*What if nobody pins the dependencies?* A teammate installs the project a month later, gets a newer major version of a library, and the model results change slightly. Nobody can tell whether the change comes from the code or from the library, so a real regression hides behind the noise.

## Common mistakes

- Installing packages globally.
- `pip install` without recording the result in a dependency file.
- Putting secrets in the front-end (anything the browser receives is public).
- Sharing keys in chat or screenshots.

## Check yourself

1. Why does a virtual environment prevent "works on my machine" problems?
2. What is the difference between pinning an application and pinning a library?
3. Why commit `.env.example` but not `.env`?
4. A key was exposed for ten minutes. What do you do?
