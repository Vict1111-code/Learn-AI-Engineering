# E01. Review a Dockerfile

**Scenario.** A teammate's pull request adds a Dockerfile for the AI service. It builds, and the app runs. Before you approve it, you check the handful of things that make an image safe, small and fast to rebuild. You write the reviewer as code, so CI can run it on every Dockerfile in the repository.

Only the Python standard library is needed (`re`).

**Task.** In `solution.py`.

- `instructions(text)`: turn a Dockerfile into a list of `(KEYWORD, arguments)` pairs. Skip blank lines and comment lines (starting with `#`), join lines that end with a backslash to the next line (with one space), upper-case the keyword, and strip the arguments.
- `review(text)`: return the codes of the problems found, in this order, each at most once:
  1. `"unpinned-base"`: the last `FROM` image has no tag, or the tag is `latest`. A digest (`@sha256:...`) counts as pinned.
  2. `"runs-as-root"`: there is no `USER`, or the last `USER` is `root` or `0`.
  3. `"cache-busting-copy"`: a `COPY` or `ADD` of the whole folder (`.` or `./`) comes before the first `RUN` that contains `pip install`, or there is no such `RUN` after it.
  4. `"secret-in-image"`: an `ENV` or `ARG` whose name contains `KEY`, `SECRET`, `TOKEN` or `PASSWORD` (any case).
  5. `"no-healthcheck"`: no `HEALTHCHECK`.
  6. `"shell-form-cmd"`: the last `CMD` (or `ENTRYPOINT`, if there is no `CMD`) does not start with `[`; also reported if there is neither.

**What if** a secret is passed as a build `ARG`? It ends up in the image's history, readable by anyone who can pull the image, even if a later step unsets it. Secrets belong in the runtime environment or a secret store, never in the image.
