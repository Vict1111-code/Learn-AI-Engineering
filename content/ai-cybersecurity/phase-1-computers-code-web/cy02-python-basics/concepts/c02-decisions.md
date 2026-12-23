---
id: c02
title: Decisions
minutes: 45
---

## Concept

So far your programs do the same thing every time. An `if` lets them choose.

```python
failed = 8

if failed >= 5:
    print("WATCH this address")
else:
    print("ok")
```

It prints:

```text
WATCH this address
```

Python works out whether `failed >= 5` is `True` or `False`. If it is true, it runs the indented lines below. If not, it runs the lines under `else`.

With more than two choices, use `elif`, which is short for "else, if":

```python
def grade(score):
    if score >= 90:
        return "distinction"
    elif score >= 80:
        return "pass"
    else:
        return "try again"

print(grade(93), grade(80), grade(79))
```

It prints:

```text
distinction pass try again
```

**Python checks from top to bottom and takes the first true one.** The rest are skipped, even if they are also true. 93 is also more than 80, but Python never gets there.

## Deep dive

**Comparisons.** Each one gives `True` or `False`.

| Write | Meaning |
| --- | --- |
| `a == b` | equal to |
| `a != b` | not equal to |
| `a < b`, `a <= b` | less than; less than or equal |
| `a > b`, `a >= b` | more than; more than or equal |
| `x in y` | x is somewhere inside y |

One `=` stores. Two `==` compare. Mixing them up is the most common mistake in this lesson.

**Joining questions.** `and` needs both to be true. `or` needs at least one. `not` turns the answer around.

```python
failed = 48
got_in = True
print(failed >= 5 and got_in)
print(failed >= 5 and not got_in)
print("root" in "Failed password for root from 203.0.113.9")
```

It prints:

```text
True
False
True
```

**A trap that catches everybody once.** This looks right and is always true:

```python
role = "cleaner"
if role == "nurse" or "doctor":
    print("may open patient files")
```

It prints:

```text
may open patient files
```

A cleaner just opened the patient files. Python read it as: is `role == "nurse"`? No. *Or* is `"doctor"` true? A text that is not empty counts as true, so yes. You must write the whole question twice, or use `in`:

```python
role = "cleaner"
if role in ("nurse", "doctor"):
    print("may open patient files")
else:
    print("refused")
```

It prints:

```text
refused
```

This is a real security bug. It did not crash, there was no warning, and in a quick test with a nurse it worked perfectly.

**What counts as false?** `0`, an empty text `""`, an empty list `[]`, `None` and `False`. Everything else counts as true. So `if name:` means "if the name is not empty".

**Order matters.** Put the most special case first. If the score check above began with `score >= 80`, nobody would ever get a distinction.

**Boundaries matter even more.** Is 80 a pass? Is 5 failures suspicious? Most mistakes in decisions happen exactly *at* the edge. Whenever you write `>=`, test three numbers: one below, the number itself, one above. In the exercises, the tests do precisely this to you.

**Deny by default.** In security, write the rule for who is *allowed*, and let everything else fall into a final "refused". The opposite, a list of who is blocked with everybody else let in, fails on the first case that you did not think of.

## Technical example

This function decides how urgent an address in a login log is. It is almost exactly what you will need in the project.

```python
def verdict(failed, got_in):
    """How worried should we be about one address?"""
    if failed >= 5 and got_in:
        return "ACT NOW"
    elif failed >= 5:
        return "WATCH"
    else:
        return "ok"

print(verdict(48, True))
print(verdict(8, False))
print(verdict(1, True))
print(verdict(5, False), verdict(4, False))
```

It prints:

```text
ACT NOW
WATCH
ok
WATCH ok
```

The third line is a person who mistyped a password once and then got in. The last line tests the boundary.

*Why 5?* It is a choice, not a law of nature. Lower, and you accuse tired nurses. Higher, and you miss patient attackers. A good analyst can say why the number is what it is, and changes it when the evidence says so.

## Real-life scenario

A pharmacy's website sells a medicine only to adults, and at most 2 packs for each order. The developer wrote:

```python
def may_buy(age, packs):
    if age > 18:
        if packs <= 2:
            return True
    return False

print(may_buy(18, 1))
print(may_buy(30, -5))
```

It prints:

```text
False
True
```

Two mistakes, both at the edges. An 18-year-old is an adult and was refused, because `>` should have been `>=`. And an order for **minus five** packs was accepted. On a real site, that order has a negative price, and the shop pays the customer.

*What if nobody tested the edges?* The first mistake brings complaints. The second one brings a person who tells his friends.

*What if the check exists only in the web page and not on the server?* Then the attacker simply does not use your web page. You will do exactly that yourself in Module 5.

The corrected version says what is allowed, and refuses the rest:

```python
def may_buy(age, packs):
    return age >= 18 and 1 <= packs <= 2

print(may_buy(18, 1), may_buy(30, -5), may_buy(30, 3), may_buy(17, 1))
```

It prints:

```text
True False False False
```

A comparison is already `True` or `False`, so you can return it directly. And Python lets you write `1 <= packs <= 2`, just as in mathematics.

## Common mistakes

- `=` where you meant `==`.
- `if role == "nurse" or "doctor"`, which is always true.
- Forgetting the colon at the end of `if`, `elif` and `else`.
- Comparing text with a number: `"5" >= 5` stops the program. Convert first.
- Writing the general case above the special one.
- Testing only the easy, middle values.

## Check yourself

1. In `grade`, what happens if you swap the first two conditions?
2. Why is `if colour == "red" or "blue":` always true?
3. Write a condition that is true when `port` is from 0 to 1023.
4. Which three values would you test for "at least 15 characters"?
5. What does "deny by default" mean? Give an example from outside computers.

## Sources

Composed from the official Python tutorial (*if* statements; more on conditions), Harvard's CS50P notes for week 1, *Automate the Boring Stuff with Python*, 3rd edition (chapter 2), and OWASP's advice on validating input and denying by default.
