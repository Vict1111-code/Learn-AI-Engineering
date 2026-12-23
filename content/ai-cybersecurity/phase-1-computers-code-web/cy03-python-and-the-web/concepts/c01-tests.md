---
id: c01
title: Tests, so you can change code without fear
minutes: 50
---

## Concept

You change one line in a program that worked yesterday. Does it still work? You could try everything again by hand. Or you could ask a program to try it for you.

A **test** is a small program that checks another one. It says: *with this input, I expect that answer.*

```python
def total(price, amount):
    return price * amount

def test_total():
    assert total(3000, 2) == 6000

test_total()
print("ok")
```

It prints:

```text
ok
```

`assert` means "this must be true". If it is, nothing happens. If it is not, the test stops and tells you.

You do not run tests one by one. The tool **pytest** finds every function whose name starts with `test_`, in every file whose name starts with `test_`, runs them all, and shows only what failed:

```text
$ python3 -m pytest
.....F..                                            [100%]
FAILED test_shop.py::test_no_items - assert 0 == None
1 failed, 7 passed in 0.03s
```

Seven dots are seven tests that passed. The `F` is the one that needs you.

## Deep dive

**Arrange, act, assert.** Almost every good test has these three steps: prepare what you need, do *one* thing, check the result.

**What should you test?** Not everything, but these four always:

1. The **normal** case. Does it do its job at all?
2. The **edges**: zero, one, exactly the limit, one above and one below.
3. **Nothing**: an empty text, an empty list, `None`.
4. **What must not work**: wrong input, and someone who is not allowed.

Beginners test only the first. Attackers try only the other three.

**Testing that something is refused.** `pytest.raises` passes only if the error really happens:

```python
import pytest

def withdraw(balance, amount):
    if amount <= 0 or amount > balance:
        raise ValueError("not possible")
    return balance - amount

def test_normal():
    assert withdraw(500, 200) == 300

def test_the_edge():
    assert withdraw(500, 500) == 0

def test_too_much_is_refused():
    with pytest.raises(ValueError):
        withdraw(500, 501)

def test_negative_is_refused():
    with pytest.raises(ValueError):
        withdraw(500, -100)

for test in (test_normal, test_the_edge, test_too_much_is_refused, test_negative_is_refused):
    test()
    print("passed:", test.__name__)
```

It prints:

```text
passed: test_normal
passed: test_the_edge
passed: test_too_much_is_refused
passed: test_negative_is_refused
```

The last one matters most. Without the check, `withdraw(500, -100)` gives 600, and the bank pays the thief.

**Is your test any good?** A test that can never fail is worse than none, because it makes you feel safe. So test the test: break the code on purpose, and look. If every test still passes, you have found something that nobody is checking.

```python
def is_adult(age):
    return age > 18                 # wrong on purpose: it should be >=

def weak_test():
    assert is_adult(30) is True
    assert is_adult(5) is False

def strong_test():
    assert is_adult(18) is True

weak_test()
print("the weak test saw nothing")
try:
    strong_test()
except AssertionError:
    print("the strong test caught it")
```

It prints:

```text
the weak test saw nothing
the strong test caught it
```

Putting small mistakes into a program to see whether the tests notice is called **mutation testing**. In the first exercise, the platform does this to *your* tests.

**Each test stands alone.** A test must not need another one to have run before it, because one day they will run in a different order. If several tests need the same preparation, pytest has **fixtures**: a function that prepares something fresh for each test that asks for it by name.

```python
# In a file such as test_notes.py. Run it with python3 -m pytest in your real terminal.
import pytest

@pytest.fixture
def notes():
    return ["buy gloves"]

def test_add(notes):
    notes.append("call Ada")
    assert len(notes) == 2

def test_starts_with_one(notes):
    assert len(notes) == 1
```

The second test still sees one note, even if the first one ran before it. Each test got its own list.

**A test for every bug.** When you find a mistake, first write a test that fails because of it. Then repair the code until the test passes. That bug can never come back without you knowing.

## Technical example

You wrote `password_problem` in the last module. These tests describe the rules more clearly than any document:

```python
def password_problem(password, username):
    if len(password) < 15:
        return "too short"
    if username and username.lower() in password.lower():
        return "contains the username"
    return None

def test_length_edge():
    assert password_problem("a" * 14, "ngozi") == "too short"
    assert password_problem("a" * 15, "ngozi") is None

def test_username_in_capitals():
    assert password_problem("i-am-NGOZI-the-nurse", "ngozi") == "contains the username"

def test_empty_password():
    assert password_problem("", "ngozi") == "too short"

def test_empty_username_blocks_nobody():
    assert password_problem("four tired goats sing", "") is None

tests = [test_length_edge, test_username_in_capitals, test_empty_password, test_empty_username_blocks_nobody]
for test in tests:
    test()
print(len(tests), "tests passed")
```

It prints:

```text
4 tests passed
```

Read only the names of the tests, from top to bottom. They are the rules. A good name says what is expected, so that when a test fails, you know what is broken before you open the file.

## Real-life scenario

A school has a small program that decides who receives a scholarship: an average of at least 70, and a family income below a limit. It has worked for three years.

A teacher asks for a small change: count sports as well. The programmer changes one function on a Friday. He tries it with one student. It works.

In August, 40 students who should have received money get a letter that says no. His change had turned `>= 70` into `> 70`. All the students with exactly 70 were refused.

*What if there had been one test, `test_exactly_70_is_accepted`?* It would have failed on Friday, two seconds after the change. He would have said "oh", and repaired it, and nobody would ever have known.

*What if he had tested by hand, as carefully as he could?* He did. People test what they have just changed. Nobody goes back to test what they did *not* mean to change.

*What if there had been 50 tests, but all with averages like 85 and 40?* They would all have passed. The number of tests means nothing. What matters is whether they stand where mistakes happen: at the edges.

## Common mistakes

- Testing only the case that works.
- A test without an `assert`. It passes whatever happens.
- One huge test that checks twenty things. When it fails, you do not know which.
- Tests that need the internet, today's date or another test.
- Changing the test so that it passes, when the code is wrong.
- Copying the code's own calculation into the test. Both will have the same mistake.

## Check yourself

1. What are the three steps of a test?
2. Which four kinds of case should you always test?
3. How do you prove that your test is able to fail?
4. You find a bug. Why should you write the test *before* you repair it?
5. A programmer says "I have 100% passing tests". What two questions do you ask?

## Sources

Composed from the pytest documentation (getting started, fixtures, assertions about expected exceptions), Harvard's CS50P notes for week 5, and the official Python documentation of `assert`.
