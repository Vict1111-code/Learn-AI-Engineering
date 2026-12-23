# E01. Tests that catch something

**Scenario.** Before you build the clinic's notes site, you need a function that decides whether a new password is acceptable. A colleague will write it. *You* write the tests. If your tests are weak, his mistakes will go into the site, and both of you will feel safe.

**The rules** for `check(password, username)`:

- It returns `"too short"` if the password has fewer than 15 characters.
- Otherwise it returns `"contains the username"` if the username is inside the password, with capital or small letters.
- Otherwise it returns `None`: the password is fine.
- An empty username must not block anybody.

**Task.** Write **at least five** test functions in `solution.py`. The name of each one starts with `test_`, and each receives the function to test as `check`:

```python
def test_a_good_password(check):
    assert check("four tired goats sing", "ngozi") is None
```

**How you are checked.** The platform runs your tests against:

1. A **correct** version. All your tests must pass.
2. **Six wrong versions**. Each has one small mistake, of the kind that real people make. For each of them, at least one of your tests must fail.

If a wrong version survives, the message tells you what kind of mistake you did not notice.

**Hints.** Go through the four kinds of case from lesson 1: normal, edges, nothing, and what must not work. The edge here is 14 and 15.

**What if** you copied the rule into the test, such as `assert check(p, u) == ("too short" if len(p) < 15 else None)`? Then your test makes the same mistake as the code. Write down the answer that *you* expect, by hand.

**This is a piece of the project.** The project needs at least ten tests of your own, and the auditor looks at whether they could catch anything.
