# Worked examples: Dev tooling

## Example 1. Reading a good and a bad pull request

| | Bad | Good |
|---|---|---|
| Title | `updates` | `fix(billing): round VAT per line, not per invoice` |
| Size | 40 files, refactor + feature + formatting | 3 files, one idea |
| Description | empty | what changed, why, how it was tested, screenshot of the failing case |
| Tests | none | new test that failed before the fix |

**Scenario.** The reviewer of the bad PR cannot tell which of the 40 files matter, so they approve it without reading. A rounding bug ships. In the good PR the reviewer sees the failing test, reads three files, and spots that the fix forgot negative amounts. *What if the review is skipped?* The bug reaches customers and the fix needs a hot patch at night.

## Example 2. A leaked key, step by step

1. A key is committed to a public repository at 14:02.
2. At 14:09 a scanner finds it. Using it costs the owner money.
3. The owner notices at 16:30 and deletes the file. **The key is still in history and still valid.**
4. Correct sequence: revoke the key at the provider, create a new one, store it in the environment, rewrite or accept the history exposure, add `.env` to `.gitignore`, add a secret scan to pre-commit and CI.

The order matters: revoking first stops the damage; cleaning the code is secondary.

## Example 3. Why Dockerfile order matters

```dockerfile
# Slow: any code edit reinstalls every dependency
COPY . .
RUN pip install -r requirements.txt

# Fast: dependencies are cached until requirements.txt changes
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
```

**Scenario.** A team edits code twenty times a day. The slow version costs three minutes per build, one hour of waiting per day across the team. The fast version rebuilds only the last layer in seconds.

## Example 4. A CI failure that saved money

A developer changes a function to accept `None` and forgets the old callers. Locally, they ran only one test file. CI runs the whole suite on a clean machine, and the failing test in an unrelated module goes red. The merge is blocked, the caller is fixed, and the bug never reaches production.

## Example 5. Which Docker layers are built again?

Docker keeps every step of a Dockerfile as a layer. When a step's inputs have not changed, it reuses the old layer; from the first step whose inputs changed, every later step runs again. This small model of the cache shows why example 3's order matters, with real numbers of seconds.

```python
def rebuild(steps, changed):
    """steps: (instruction, files it reads, seconds). Return the steps that run again."""
    again, dirty = [], False
    for text, reads, seconds in steps:
        dirty = dirty or bool(reads & changed)
        if dirty:
            again.append((text, seconds))
    return again


code = {"app.py", "pricing/vat.py"}
slow = [("COPY . .", code | {"requirements.txt"}, 1),
        ("RUN pip install -r requirements.txt", set(), 180)]
fast = [("COPY requirements.txt .", {"requirements.txt"}, 1),
        ("RUN pip install -r requirements.txt", set(), 180),
        ("COPY . .", code | {"requirements.txt"}, 1)]

for name, steps in (("slow order", slow), ("fast order", fast)):
    again = rebuild(steps, changed={"pricing/vat.py"})
    print(name, "->", [t for t, _ in again], sum(s for _, s in again), "s")
print("new dependency ->", sum(s for _, s in rebuild(fast, {"requirements.txt"})), "s")
```

It prints:

```text
slow order -> ['COPY . .', 'RUN pip install -r requirements.txt'] 181 s
fast order -> ['COPY . .'] 1 s
new dependency -> 182 s
```

Editing one line of code costs 181 seconds in the slow order and 1 second in the fast one. Only a change to `requirements.txt` pays the full price again, and that is fair: the dependencies really changed.

**Scenario.** A team of four rebuilds the image about twenty times a day each. *What if* they keep the slow order? 80 builds of three minutes is four hours of waiting every day, for nothing.

## Example 6. Scan only what a commit adds

A pre-commit hook does not need to read the whole repository. It reads the diff and looks at the lines that start with `+`, because only those are new. The key below is invented and has the right shape on purpose.

```python
import re

diff = """\
--- a/config.py
+++ b/config.py
@@ -1,3 +1,4 @@
 REGION = "eu-west-1"
-API_KEY = os.environ["API_KEY"]
+API_KEY = "AKIAEXAMPLEFAKE12345"
+TIMEOUT = 30
"""

AWS = re.compile(r"AKIA[0-9A-Z]{16}")
for number, line in enumerate(diff.splitlines(), start=1):
    if line.startswith("+") and not line.startswith("+++") and AWS.search(line):
        print(f"diff line {number}: looks like an AWS access key, commit refused")
print("lines added:", sum(1 for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")))
```

It prints:

```text
diff line 6: looks like an AWS access key, commit refused
lines added: 2
```

The message says where and what kind of key, never the key itself, so the hook's output is safe to show in a shared terminal or a CI log.

**Scenario.** A developer replaces the environment lookup with the real key "just to test quickly". *What if* the hook were not there? The commit is pushed, and bots that watch public repositories can find the key within minutes. Deleting the file afterwards does not help: the key is still in the history. Revoke it first, as example 2 says.

## Example 7. Two lock files, one surprise

The same `requirements.txt` without pins was installed on two days. Comparing the two `pip freeze` outputs shows what "newest today" really did.

```python
march = "numpy==1.26.4\npandas==2.2.1\nrequests==2.31.0\nurllib3==2.2.1\n"
june = "numpy==2.0.0\npandas==2.2.2\nrequests==2.32.3\nurllib3==2.2.1\ncharset-normalizer==3.3.2\n"


def read(text):
    return dict(line.split("==") for line in text.splitlines() if line)


a, b = read(march), read(june)
for name in sorted(a.keys() | b.keys()):
    if a.get(name) != b.get(name):
        old, new = a.get(name, "-"), b.get(name, "-")
        major = old != "-" and new != "-" and old.split(".")[0] != new.split(".")[0]
        print(f"{name:20} {old:>8} -> {new:<8}{'  MAJOR' if major else ''}".rstrip())
```

It prints:

```text
charset-normalizer          - -> 3.3.2
numpy                  1.26.4 -> 2.0.0     MAJOR
pandas                  2.2.1 -> 2.2.2
requests               2.31.0 -> 2.32.3
```

One line says `MAJOR`: NumPy went from 1 to 2, and a major version is allowed to break things. The versions here are only an illustration, but the pattern is real: nothing in the code changed, and the program is not the same program any more.

**Scenario.** A model's accuracy drops by two points between March and June, and the team spends a week looking at the data. *What if* they had pinned and committed the March file? The June install would have been identical, and an upgrade would have been a pull request that somebody reviewed on purpose.

## Example 8. From commit messages to the next version

The release script reads the first line of every commit since the last tag and chooses the bump. It is exercise 1 and exercise 5 working together.

```python
import re

HEADER = re.compile(r"(?P<type>[a-z]+)(\([^()]+\))?(?P<bang>!)?: \S")
RANK = {"feat": 2, "fix": 1, "perf": 1}

commits = ["docs: explain VAT_RATE", "fix(vat): round per line", "feat(settings): read SERVICE_NAME",
           "chore: bump pytest", "update stuff"]
kinds = []
for c in commits:
    m = HEADER.match(c)
    kinds.append(0 if not m else 3 if m.group("bang") else RANK.get(m.group("type"), 0))
    print(f"{c:36} -> {['nothing', 'patch', 'minor', 'major'][kinds[-1]]}")
major, minor, patch = 1, 3, 2
bump = max(kinds)
print("1.3.2 ->", {3: f"{major + 1}.0.0", 2: f"{major}.{minor + 1}.0", 1: f"{major}.{minor}.{patch + 1}",
                   0: "1.3.2"}[bump])
```

It prints:

```text
docs: explain VAT_RATE               -> nothing
fix(vat): round per line             -> patch
feat(settings): read SERVICE_NAME    -> minor
chore: bump pytest                   -> nothing
update stuff                         -> nothing
1.3.2 -> 1.4.0
```

"update stuff" does not follow the format, so it counts for nothing. If it had been the only commit with a real change, the release would have kept the old number and users would not have known to upgrade.

**Scenario.** Another team pins your package with `>=1.3,<2`. *What if* you had made a breaking change and released it as `1.4.0`? Their next install takes it without a question and their build breaks. The `!` in one commit message would have made it `2.0.0`, which their range refuses.
