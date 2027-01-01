# E05. Which layers rebuild?

**Scenario.** Chidi's team in Enugu builds the Kora Assist image about forty times a day. Every build takes four minutes, and most of that is `pip install`, even when someone only fixed a typo in a prompt file. Docker keeps a **cache** of every layer: a step is reused if the step itself and everything before it are unchanged, and, for `COPY` and `ADD`, if the files it copies are unchanged. The moment one step must run again, every step after it runs again too. You write the tool that tells a teammate, before they push, which steps their change will rebuild and how long it will cost.

Only the Python standard library is needed.

**Task.** In `solution.py`. The Dockerfile has one stage (one `FROM`) and one instruction per line.

- `steps(text)`: the instructions as a list of `(KEYWORD, arguments)` pairs, in order. Skip blank lines and lines starting with `#`. Upper-case the keyword and strip the arguments.
- `sources(args)`: for a `COPY` or `ADD`, the paths it copies: every word of `args` except the last one (the destination) and except words starting with `--` (options such as `--chown=10001`).
- `touches(source, path)`: does a change to the file `path` affect a step that copies `source`? `True` if `source` is `.` or `./`, if `path == source`, or if `path` is inside the folder `source` (with or without a trailing `/`). Paths are written without a leading `./`.
- `rebuilt(text, changed)`: `changed` is a set of file paths that differ from the last build. Return the **1-based numbers** of the steps (in the list from `steps`) that must run again, in order. A `COPY` or `ADD` is rebuilt if any changed file touches any of its sources; every step after a rebuilt step is rebuilt as well. `FROM`, `RUN`, `ENV` and the rest are rebuilt only because a step before them was.
- `rebuild_seconds(text, changed, seconds)`: `seconds` is a list with the time of each step, in the same order. Return the total time of the rebuilt steps, rounded to 1 place.

**Why this is a piece of the project.** The project's Dockerfile must install dependencies before copying the code. This tool shows why in seconds, not in rules: with the right order, a code change rebuilds only the last few cheap steps.

**What if** you copy the whole folder first, "to keep it simple"? Every change to any file, even a README, invalidates that `COPY`, so `pip install` after it runs again on every build. Forty builds a day at three extra minutes each is two hours of waiting, every day, for nothing.

**What if** a file that the image does not need keeps changing, like test data or `.git`? With `COPY . .` it still breaks the cache. A `.dockerignore` keeps such files out of the build, so they cannot.

*Adapted from the 01 Edu subject [play-with-containers, the Dockerfile layers tip](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/14-Cloud-DevOps/play-with-containers), rewritten for this course.*
