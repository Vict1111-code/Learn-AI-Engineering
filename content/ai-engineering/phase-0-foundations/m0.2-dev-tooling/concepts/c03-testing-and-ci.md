---
id: c03
title: Automated tests and continuous integration
minutes: 40
---

## In plain words

A test is tasting the soup before the plate leaves the kitchen. CI is a taster who stands at the kitchen door and tastes every plate, every time, with a clean spoon. Because the taster never gets tired and never skips a plate, the cook can change the recipe without fear. The one thing to remember: a check that is not automatic will be skipped one day, usually on the busiest day.

## Concept

A **test** is a small program that checks that your code does what you claim. **Continuous integration (CI)** runs those tests automatically on every push or pull request on a clean machine. Together they turn "I think it works" into "it worked on a fresh machine ten seconds ago", and they let you change code without fear.

## Deep dive

**The shape of a good test.** Arrange (build a small input), act (call the function), assert (compare with the expected result). A test should fail for one reason, run in milliseconds, and not depend on the network, the clock or the order of other tests. In Python, `pytest` finds functions named `test_*` and uses plain `assert`; failures show the values involved.

**What to test.** The happy path, the edges (empty input, one item, the maximum), and the failures (invalid input should raise a clear error). Bugs cluster at boundaries. When you find a bug, write a test that fails because of it first, then fix the code: the test then guards against it forever.

**Making code testable.** Code that reads the clock, calls the network or generates random numbers directly is hard to test. Pass those in as arguments: the retry exercise takes a `sleep` function, the token bucket takes a `clock`. In tests you pass a fake that is instant and predictable. This single idea (dependency injection) makes most code testable.

**CI in practice.** A workflow file in `.github/workflows/` tells GitHub Actions what to run: check out the code, set up Python, install dependencies, run `pytest`. If the job fails, the PR shows a red cross and, with branch protection, cannot merge. Keep CI fast (minutes, not tens of minutes) or people stop waiting for it. Cache dependencies. Run the same command locally as in CI so there is no "CI-only" failure mode.

**Beyond unit tests.** Linting (`ruff`) and type checking (`mypy` or `pyright`) catch another class of mistakes without running the code. For AI systems you will later add *evaluations*: tests whose outcome is a score over a dataset, not a pass/fail; the same CI gate idea applies.

## Technical example

```yaml
# .github/workflows/ci.yml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12", cache: pip }
      - run: pip install -r requirements.txt
      - run: pytest -q
```

```python
def test_parse_rejects_empty():
    import pytest
    with pytest.raises(ValueError):
        parse_commit("")
```

## Real-life scenario

A small team ships a price-calculation service. A developer "tidies" the rounding function; nobody reruns the old spreadsheet comparison. For two weeks customers in one region are undercharged by one naira per item, which adds up to a real loss before finance notices.

With a test that pins the rounding rule (`assert add_vat(1000.0) == 1075.0`) and CI that blocks merging when it fails, the same tidy-up is caught in the pull request, in under a minute, before it reaches a customer.

*What if there are no tests at all?* Every change becomes a gamble. Developers stop touching old code because they fear breaking it, the code rots, and a simple feature that should take a day takes a week of manual checking.

## Common mistakes

- Tests that call the real network or depend on today's date.
- Asserting too little (`assert result`) so the test passes for wrong answers.
- Letting a red CI sit for days until everyone ignores it.
- Testing implementation details instead of behaviour.

## Check yourself

1. Why does the retry exercise take a `sleep` argument?
2. Name three kinds of input you should test for any parsing function.
3. What does CI give you that running tests on your laptop does not?
4. You find a bug in production. What do you do before fixing it?
