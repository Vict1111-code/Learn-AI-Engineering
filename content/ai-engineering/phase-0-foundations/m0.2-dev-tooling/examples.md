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
