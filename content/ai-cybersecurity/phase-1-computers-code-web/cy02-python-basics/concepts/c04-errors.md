---
id: c04
title: Errors, and how to read them
minutes: 50
---

## Concept

Your programs will stop with errors every day, for as long as you write programs. Professionals do not have fewer errors. They read them faster.

An error message is not a punishment. It is a witness. It tells you **where** the program was, and **why** it stopped. This program has a mistake:

```python
def average(numbers):
    return sum(numbers) / len(numbers)

print(average([]))
```

It stops with:

```text
Traceback (most recent call last):
  File "practice.py", line 4, in <module>
    print(average([]))
          ~~~~~~~^^^^
  File "practice.py", line 2, in average
    return sum(numbers) / len(numbers)
           ~~~~~~~~~~~~~^~~~~~~~~~~~~~
ZeroDivisionError: division by zero
```

**Read it from the bottom up.**

1. The last line is the *reason*: something was divided by zero.
2. The lines above it are the *place*: line 2, inside `average`.
3. Above that is *how the program got there*: line 4 called `average` with an empty list.

The mistake shows itself on line 2. Its **cause** is the empty list on line 4. The place where a program stops is often not the place where it went wrong.

## Deep dive

**Three kinds of error.**

- **Syntax errors**: Python cannot read what you wrote, for example because of a missing bracket. Nothing runs at all. Look at the line named, and at the line *before* it.
- **Exceptions**: Python understood you, but something impossible happened while running.
- **Wrong answers**: no message at all, and the result is wrong. These are the dangerous ones.

**The exceptions you will meet this week.**

| Name | What it usually means |
| --- | --- |
| `NameError` | you used a name that does not exist. A typing mistake, or it was created somewhere else |
| `TypeError` | the wrong type of value: text plus number, or a missing argument |
| `ValueError` | the right type but an impossible value: `int("abc")` |
| `IndexError` | you asked for item 5 of a list that has 3 |
| `KeyError` | this key is not in the dictionary |
| `AttributeError` | this value cannot do that. Very often the value is `None` |
| `FileNotFoundError` | no file with that name *in this folder* |
| `IndentationError` | the spaces at the start of the lines do not agree |

**Handling an error you expect.** Some errors are not your fault. A person types "five", or a file is missing. Use `try` and `except` for these:

```python
def read_age(text):
    try:
        return int(text)
    except ValueError:
        return None

print(read_age("34"))
print(read_age("thirty"))
```

It prints:

```text
34
None
```

Python tries the lines under `try`. If a `ValueError` happens, it jumps to `except` and continues.

**Two rules for `except`.**

1. **Name the error.** A bare `except:` catches everything, including your own typing mistakes. It hides the witness.
2. **Keep the `try` small.** Put in it only the line that can fail in the way you expect.

This is what hiding the witness looks like:

```python
def count_failed(lines):
    try:
        total = 0
        for line in lines:
            if "Failed" in line:
                totl = total + 1
        return totle
    except:
        return 0

print(count_failed(["Failed", "Failed"]))
```

It prints:

```text
0
```

There are two typing mistakes in it. Without the `except`, Python would have told you at once. With it, the program calmly reports "no failed logins" while somebody is attacking. In security, a tool that fails *silently* is worse than one that crashes, because people believe it.

**Raising an error yourself.** When a function is given something impossible, stop early and say why:

```python
def share(total, people):
    if people <= 0:
        raise ValueError(f"people must be 1 or more, not {people}")
    return total // people

try:
    share(5000, 0)
except ValueError as problem:
    print("Problem:", problem)
```

It prints:

```text
Problem: people must be 1 or more, not 0
```

**How to find a wrong answer.** There is no message, so you make your own evidence:

1. Make the input as small as possible. Three lines, not three thousand.
2. Write down what you expect *before* you run it.
3. Print the values in the middle: `print(repr(line))`. `repr` shows hidden things such as spaces and line endings.
4. Find the first place where the value is not what you expected. The mistake is just above it.
5. Change **one** thing. Run again.

**Write down what must be true.** `assert` stops the program when something is false. A few of these make a test, and a test keeps checking for you after you have forgotten the details:

```python
def verdict(failed):
    return "WATCH" if failed >= 5 else "ok"

assert verdict(5) == "WATCH"
assert verdict(4) == "ok"
assert verdict(0) == "ok"
print("all tests passed")
```

It prints:

```text
all tests passed
```

## Technical example

A colleague's program should print the most common address. It prints the wrong one:

```python
addresses = ["10.0.0.9 ", "10.0.0.5", "10.0.0.5", "10.0.0.9", "10.0.0.9"]
counts = {}
for a in addresses:
    counts[a] = counts.get(a, 0) + 1
print(max(counts, key=counts.get))
for key, n in counts.items():
    print(repr(key), n)
```

It prints:

```text
10.0.0.5
'10.0.0.9 ' 1
'10.0.0.5' 2
'10.0.0.9' 2
```

Without `repr` you would see `10.0.0.9` twice and think that Python had gone mad. With it, the hidden space is visible. One of the lines had a space at the end, so the attacker was split into two. The fix is `a.strip()` before counting.

Notice the method. We did not stare at the code. We printed the *data*, and the data confessed.

## Real-life scenario

A hospital runs a small program every night that copies patient records to a second disk. It has worked for a year. On the day the main disk fails, the copy is empty.

Someone had written:

```text
try:
    copy_records()
except:
    pass
```

`pass` means "do nothing". Six months ago the second disk became full, and every night since then the copy failed, was caught, and was thrown away. The program told nobody. Every morning, everybody believed that there was a backup.

*What if it had simply crashed?* Someone would have seen the error on the second day, bought a disk, and forgotten all about it.

*What if it had caught only the error it expected, and sent a message?* Then the full disk would have been a small job on a Tuesday. This is the right design: handle what you understand, report it, and let everything else be loud.

*What if you are asked to make an error message "go away" before a demonstration?* Ask what it is telling you first. The message is almost never the problem.

And the other side of the same coin: do not show the full traceback to a *stranger* on a website. It can reveal file names, versions and even parts of the data. Show the visitor "something went wrong", and keep the details in your own log.

## Common mistakes

- Reading only the first line of a traceback. The reason is at the bottom.
- `except:` or `except Exception: pass`.
- Changing five things at once and not knowing which one helped.
- Pasting the error into a search engine before reading it yourself.
- Thinking "no error" means "correct".

## Check yourself

1. In the first traceback, which line shows the mistake, and which line caused it?
2. You see `AttributeError: 'NoneType' object has no attribute 'split'`. What probably happened earlier?
3. Why is `except: pass` in a backup program dangerous?
4. What does `repr` show that `print` hides?
5. Break a program of your own in five different ways. Write down what each message says and what it means.

## Sources

Composed from the official Python tutorial (errors and exceptions), Harvard's CS50P notes for weeks 3 and 5 and its short on debugging, *Automate the Boring Stuff with Python*, 3rd edition (chapter 5), and OWASP's guidance on error handling.
