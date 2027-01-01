---
id: c02
title: Containers done well
minutes: 45
---

## In plain words

A container image is like a sealed lunch box. You pack the food, the spoon and the napkin together, so the lunch is the same whether you open it at home, at school or on the bus. If you pack it carefully, it is light, it has nothing in it that should not be there (like the house key), and you can repack it quickly when you change only the sandwich. If you pack it badly, you carry too much and you have to unpack everything for one small change. The thing to remember: pack the parts that rarely change first, and never pack a secret.

## Concept

A **container image** packages your service with everything it needs to run: the operating system libraries, the Python runtime, your dependencies and your code. The same image runs on a laptop, in CI and in production, which removes a whole class of "works on my machine" problems. A **Dockerfile** is the recipe that builds it, one instruction per step, and each step produces a cached **layer**.

A good image for a service is:

- **reproducible**: built from a pinned base and pinned dependencies, so building again gives the same result;
- **fast to rebuild**: ordered so that a code change does not reinstall every dependency;
- **small**: a slim base and nothing the service does not need at run time;
- **safe**: no secrets inside, running as a non-root user, with known contents you can scan;
- **operable**: a health check, a clean shutdown, logs to standard output.

## Deep dive

**Pin the base image.** `FROM python` means "whatever the latest image is today". Two builds a week apart can differ, and a broken upstream release breaks you without any change of yours. Pin to a version tag such as `python:3.12.8-slim-bookworm`. A tag can still be moved by its publisher; a **digest** (`@sha256:...`) cannot. Docker's own guidance notes the trade-off: a digest guarantees the same image but you must update it yourself to get security fixes, so teams pin digests and let a bot such as Dependabot propose updates.

**Order for the cache.** Docker reuses a layer if the instruction and its inputs have not changed, and rebuilds everything after the first change. So copy the dependency list first, install, and only then copy the code:

```dockerfile
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
```

Now a code change rebuilds only the last layer. With `COPY . .` first, every change reinstalls every package. Pin dependency versions in the requirements file (or a lock file) too.

**Keep it small.** Use a slim base. Use `--no-cache-dir` for pip. With **multi-stage builds**, compile or download in a first stage with all the build tools, then copy only the results into a clean final stage. A `.dockerignore` file keeps `.git`, test data, notebooks and `.env` files out of the build context entirely. For GPU images, the CUDA libraries alone can be several gigabytes; start from the serving engine's official image rather than building your own.

**No secrets in the image.** Anything in a layer can be read by anyone who can pull the image, including values set with `ENV` or passed as build `ARG`s, even if a later step deletes them. API keys, database passwords and tokens belong in the runtime environment, injected by the platform from a secret store. If a secret ever lands in an image or a repository, treat it as leaked: revoke and replace it first, then clean up.

**Not root.** By default, processes in a container run as root. If an attacker gets code execution through your app (Module 5.5), root makes every other mistake worse. Create a user with an explicit numeric ID and switch to it with `USER`.

**Exec form and signals.** Write `CMD ["gunicorn", "server:app"]`, not `CMD gunicorn server:app`. The shell form starts a shell that becomes process 1 and does not pass on the stop signal, so the platform waits and then kills your server mid-request. With exec form, the server receives the signal and can finish its requests and shut down cleanly.

**Health checks.** A `HEALTHCHECK` (or the platform's equivalent, such as a readiness probe) should ask the app itself whether it can serve, for example `/health` returning `200` once the model client and database connection are ready. A process that is running but cannot answer is not healthy.

## Technical example

Review two Dockerfiles with a few of the rules above:

```python
def review(text):
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
    words = [l.split()[0].upper() for l in lines]
    found = []
    base = next(l.split()[1] for l in lines if l.upper().startswith("FROM"))
    if ":" not in base or base.endswith(":latest"):
        found.append("unpinned base image")
    if "USER" not in words:
        found.append("runs as root")
    first_copy_all = next((i for i, l in enumerate(lines) if l.upper().startswith("COPY . ")), None)
    first_pip = next((i for i, l in enumerate(lines) if "pip install" in l), None)
    if first_copy_all is not None and (first_pip is None or first_copy_all < first_pip):
        found.append("code copied before dependencies (slow rebuilds)")
    if any(w in ("ENV", "ARG") and any(s in l.upper() for s in ("KEY", "TOKEN", "SECRET")) for w, l in zip(words, lines)):
        found.append("secret in the image")
    return found or ["looks good"]

quick = "FROM python\nENV OPENAI_API_KEY=sk-test\nCOPY . .\nRUN pip install -r requirements.txt\nCMD python server.py"
careful = ("FROM python:3.12.8-slim-bookworm\nCOPY requirements.txt .\nRUN pip install -r requirements.txt\n"
           "COPY . .\nUSER 10001\nCMD [\"python\", \"server.py\"]")
print("quick:  ", review(quick))
print("careful:", review(careful))
```

It prints:

```text
quick:   ['unpinned base image', 'runs as root', 'code copied before dependencies (slow rebuilds)', 'secret in the image']
careful: ['looks good']
```

Exercise 1 builds a fuller reviewer, and the project's checker uses the same rules on your Dockerfile.

## Real-life scenario

A startup's image for its AI service was 9 GB and took 25 minutes to build in CI. Every code change reinstalled PyTorch, because the Dockerfile began with `COPY . .`, and the build context included 4 GB of evaluation data and a `.env` file with production keys. The fix took an afternoon: a `.dockerignore`, dependencies installed before the code, a multi-stage build that left the compilers behind, and the keys moved to the platform's secret store and rotated. The image fell to 2.1 GB, rebuilds after a code change took 90 seconds, and the leaked keys were dead before anyone could use them.

**What if** the image had been pushed to a public registry? The keys would have been readable by anyone, and automated scanners find exposed keys within minutes. Rotation first, cleanup second, is the only safe order.

## Common mistakes

- `FROM python:latest` or an unpinned base.
- `COPY . .` before installing dependencies.
- Secrets in `ENV`, `ARG` or a copied `.env` file.
- Running as root.
- Shell-form `CMD`, so the server never receives the stop signal.
- A huge build context because there is no `.dockerignore`.

## Check yourself

1. Why does the order of `COPY` and `RUN` matter for build time?
2. What is the trade-off between pinning a tag and pinning a digest?
3. A secret was in an image layer that a later step deleted. Is it safe? What do you do?
4. Why should `CMD` use the JSON list form?
