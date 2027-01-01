---
id: c04
title: Containers and Docker basics
minutes: 40
---

## In plain words

A container is like a packed lunch box: the food, the spoon and the napkin travel together, so lunch is the same wherever the box is opened. The image is the box exactly as it was packed at home, and nobody changes it afterwards. A container is one copy of that box being opened and used. The Dockerfile is the written packing list, one step per line, so anybody can pack the same box again. The one thing to remember: if it runs in the box on your laptop, it runs the same way in the box on a server.

## Concept

A **container** is a running process packaged with everything it needs (the language runtime, libraries and files) and isolated from the rest of the machine. An **image** is the read-only template a container starts from. A **Dockerfile** is the recipe for building an image. A **registry** (such as Docker Hub) stores images you can pull.

The practical promise: if it runs in the container on your laptop, it runs the same way on a teammate's laptop and on a server. For AI work this matters a lot, because model libraries have fragile, interlocking versions.

## Deep dive

**Images are layered and immutable.** Each instruction in a Dockerfile adds a layer. Docker caches layers, so ordering matters: put the things that rarely change (installing dependencies) before the things that change often (your source code). Otherwise every code edit reinstalls everything. Once built, an image never changes; to change it you build a new one. Ten containers from one image start from identical files.

**Containers are cheap and disposable.** Anything written inside a container's own filesystem disappears when the container is removed. Persistent data goes in a **volume** or in an external database. Treat containers as cattle, not pets: stop, delete, recreate.

**A minimal Python Dockerfile.**

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
USER nobody
CMD ["python", "-m", "myservice"]
```

Notice the order (requirements first, code second), the slim base image (smaller download and less attack surface) and the non-root user (a compromised app should not have administrator rights).

**Ports and environment.** A container's network is isolated; `docker run -p 8000:8000` maps a host port to a container port. Configuration and secrets are passed as environment variables at run time (`-e ANTHROPIC_API_KEY`), never baked into the image: anyone who can pull the image can read its layers.

**Docker Compose** describes several containers (your app, a database) in one file and starts them with one command, which is how you run a realistic local setup.

**.dockerignore.** Like `.gitignore`, it keeps `.git`, `.venv`, `.env` and big data out of the build context. Forgetting it makes builds slow and can copy secrets into the image.

## Real-life scenario

A team trains a small model on one engineer's laptop with a specific version of a numerical library. The service then fails on the server because the server has a different version; the engineer spends two days chasing differences. With a Dockerfile that installs the pinned versions, the server runs the same image the engineer tested, and the difference disappears.

*What if the `.env` file is copied into the image?* The image is pushed to a shared registry; every colleague (and anyone who gets access) can extract the key from a layer. This is why secrets are injected at run time.

## Common mistakes

- Copying the whole project before installing dependencies, which destroys layer caching.
- Running as root.
- Baking secrets into the image.
- Using `latest` tags, which change under you.

## Check yourself

1. What is the difference between an image and a container?
2. Why does the Dockerfile above copy `requirements.txt` before the rest of the code?
3. Where should a database's data live, and why?
4. How do you give a container an API key safely?
