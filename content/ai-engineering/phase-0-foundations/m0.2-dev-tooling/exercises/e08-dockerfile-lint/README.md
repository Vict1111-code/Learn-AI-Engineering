# E08. A Dockerfile that a reviewer would accept

**Scenario.** Every project in your team ships with a Dockerfile, and the same four mistakes come back in review again and again: a base image without a fixed tag, the code copied in before the dependencies (so every edit reinstalls everything), a container that runs as root, and a secret baked into the image with `ENV`. Images also lack labels, so nobody knows later which repository an old image came from. You will write the linter that catches these before a human has to.

**Task.** In `solution.py` write `lint_dockerfile(text) -> list[tuple[int, str]]`. Return `(line, rule)` pairs sorted by line, then by rule. Line numbers are 1-based.

- Blank lines and lines that start with `#` are not instructions. An instruction may continue on the next lines when a line ends with `\`; it counts as being on its first line. Instruction words are case-insensitive (`from` is `FROM`).
- `pin-base-image`: a `FROM` whose image has no tag (`FROM python`) or the tag `latest`. A digest (`python@sha256:...`) counts as pinned. `FROM x AS name` is allowed, and `FROM name` that refers to an earlier stage's name is not an image, so it is fine.
- `copy-before-install`: a `COPY` whose first source is `.` (the whole folder), when a later `RUN` in the same stage contains `pip install`. Report it on the `COPY` line.
- `no-root`: the last stage has no `USER`, or its last `USER` is `root` or `0`. Report it on the last stage's `FROM` line.
- `secret-in-image`: an `ENV` or `ARG` that sets a name containing `KEY`, `SECRET`, `TOKEN` or `PASSWORD` (any case), in either form `ENV NAME=value` or `ENV NAME value`. An `ARG` with no value is fine.
- `add-labels`: the file has no `LABEL` instruction at all. Report it on line `0`, because it is about the whole file.

**Why this is a piece of the project.** The project's Dockerfile must use a slim, pinned base image, install the dependencies before the code and run as a non-root user. Run this linter over it, and the review can be about your code instead.

**What if** the base image is `python:latest`? It is a different image next month, and the build that passed today may fail, or worse, pass with other library versions. A fixed tag such as `python:3.12-slim` changes only when you change it.

**What if** you put a key in `ENV` and delete it in a later line? Every line of a Dockerfile makes a layer, and the old layer with the key is still inside the image. Anyone who pulls the image can read it. Pass secrets when the container runs, never when the image is built.

*Adapted from the 01 Edu subject [ascii-art-web-dockerize](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/01-Imperative-Go/ascii-art-web/dockerize) (Dockerfile good practices and metadata labels), rewritten for this course.*
