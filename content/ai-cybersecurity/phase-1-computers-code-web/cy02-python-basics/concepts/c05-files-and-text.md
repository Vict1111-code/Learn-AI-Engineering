---
id: c05
title: Files and text
minutes: 55
---

## Concept

Until now your data disappeared when the program ended. Files keep it. And to Python, **a text file is a sequence of lines** that you can loop over, exactly like a list.

```python
with open("visits.txt", "w") as f:
    f.write("ngozi 08:01\n")
    f.write("bello 08:03\n")

with open("visits.txt") as f:
    for line in f:
        print(line.strip())
```

It prints:

```text
ngozi 08:01
bello 08:03
```

- `open` opens the file. The second word says what for: `"r"` to read (the normal choice), `"w"` to write, `"a"` to add at the end.
- `with` closes the file for you when the indented part ends, even if an error happens.
- `\n` is the character for "new line". `write` does not add it for you.
- Every line you read still has its `\n` at the end. `strip()` removes it.

## Deep dive

**`"w"` destroys.** The moment you open an existing file with `"w"`, its old contents are gone, before you have written a single letter. It is the `>` of Module 1. Use `"a"` to add. Never open evidence with `"w"`.

**Where is the file?** `open("auth.log")` looks in the folder that you *ran the program from*, which may not be the folder that the program is in. When you get `FileNotFoundError`, first run `pwd` and `ls`. It is nearly always the wrong folder.

**Read line by line, not all at once.** `for line in f` keeps only one line in memory at a time, so it works on a file of 10 GB. `f.read()` loads everything. For a log, always loop.

**Strange characters.** Files are bytes, and turning them into text needs an *encoding*. Say which one, and say what to do with a damaged character:

```python
with open("odd.log", "wb") as f:
    f.write(b"ok line\nbad \xff line\n")

with open("odd.log", encoding="utf-8", errors="replace") as f:
    print(len(f.readlines()))
```

It prints:

```text
2
```

Without `errors="replace"`, one damaged character stops the whole program. An attacker who knows that can send one strange character and blind your tool for the rest of the day.

**Taking a line apart.** These string methods do most of the work in this course:

| Method | What it does | Example | Result |
| --- | --- | --- | --- |
| `strip()` | removes spaces and `\n` from both ends | `" a \n".strip()` | `"a"` |
| `split()` | cuts at spaces into a list | `"a b  c".split()` | `["a", "b", "c"]` |
| `split(",")` | cuts at each comma | `"a,b".split(",")` | `["a", "b"]` |
| `rsplit(x, 1)` | cuts once, at the **last** `x` | `"a-b-c".rsplit("-", 1)` | `["a-b", "c"]` |
| `startswith(x)` | True or False | `"root".startswith("ro")` | `True` |
| `lower()` | small letters | `"Ada".lower()` | `"ada"` |
| `replace(a, b)` | swaps every `a` for `b` | `"a.b".replace(".", "-")` | `"a-b"` |

Strings never change. Each method gives you a *new* text, so you must store it: `line = line.strip()`.

**Never trust the shape of a line.** Real files contain empty lines, half lines from a power cut, and lines that somebody made strange on purpose. Before you use item 3, check that there are at least 4 items.

**Writing results.** Many programs can open a `.csv` file, which is only text with commas. The `csv` module takes care of values that contain commas themselves:

```python
import csv

rows = [("203.0.113.9", 48, "ACT NOW"), ("198.51.100.77", 8, "WATCH")]
with open("report.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["address", "failed", "verdict"])
    writer.writerows(rows)

with open("report.csv") as f:
    print(f.read().strip())
```

It prints:

```text
address,failed,verdict
203.0.113.9,48,ACT NOW
198.51.100.77,8,WATCH
```

**Letting the user choose the file.** When you run `python logreader.py auth.log`, Python puts the words into a list called `sys.argv`. Item 0 is the name of the program and item 1 is `auth.log`:

```text
import sys

if len(sys.argv) < 2:
    sys.exit("Use: python logreader.py <log file>")
filename = sys.argv[1]
```

`sys.exit("message")` shows the message and stops the program with a failure code, so that other programs also know that it did not work.

## Technical example

Read a log, and survive a missing file. This is the skeleton of your project:

```python
def read_lines(filename):
    """All lines of a file without their line endings, or None if there is no such file."""
    try:
        with open(filename, encoding="utf-8", errors="replace") as f:
            return [line.rstrip("\n") for line in f]
    except FileNotFoundError:
        return None

with open("small.log", "w") as f:
    f.write("Failed password for root from 203.0.113.9 port 50100 ssh2\n\n")

print(read_lines("small.log"))
print(read_lines("missing.log"))
```

It prints:

```text
['Failed password for root from 203.0.113.9 port 50100 ssh2', '']
None
```

`[... for line in f]` is a short way to build a list: "the line without its ending, for each line in f".

Now take one line apart. Where is the address? After the word `from`. The first idea is this:

```python
line = "Failed password for root from 203.0.113.9 port 50100 ssh2"
print(line.split(" from ")[1].split()[0])
```

It prints:

```text
203.0.113.9
```

It works, and it is **unsafe**. In a log like this, the attacker chooses the username. So he tries to log in as the user `x from 192.168.1.20`:

```python
line = "Failed password for invalid user x from 192.168.1.20 from 203.0.113.9 port 50100 ssh2"
print("first from:", line.split(" from ")[1].split()[0])
print("last from: ", line.rsplit(" from ", 1)[1].split()[0])
```

It prints:

```text
first from: 192.168.1.20
last from:  203.0.113.9
```

With the first version, your report blames a computer inside the clinic, and Ngozi has some explaining to do. With the second, it blames the attacker. The server writes the real address *last*, so take the last one.

This is called **log injection**, and it teaches the most important habit in this whole course: **for each piece of data, ask who was able to choose it.**

## Real-life scenario

A charity keeps its donors in a spreadsheet that was saved as text. A volunteer writes a program to send thank-you messages. She cuts each line at the commas: name, amount, phone.

One donor is `Okafor, Mrs. Grace`. Her line has one comma more than the others. From her line, the "amount" is `Mrs. Grace` and the "phone" is the amount.

*What if the program trusts the shape?* It stops at that line with an error, and all the donors after her never get a message. Or it is worse: it does not stop, and sends a message to the number `5000`.

*What if she skips bad lines silently?* Mrs. Okafor is never thanked, and nobody knows why she stopped giving. **Count what you skip, and show the number.** "Sent 212, skipped 1" makes somebody go and look.

*What if she had used the `csv` module?* It understands quotation marks, so `"Okafor, Mrs. Grace"` stays in one piece. For a common format, use the tool that already knows its rules.

*What if she tests on the only copy of the file, and opens it with `"w"` by mistake?* There are no donors any more. Work on a copy.

## Common mistakes

- Opening a file with `"w"` when you meant `"a"` or `"r"`.
- Forgetting the `\n` when writing, so that everything is on one line.
- Forgetting to `strip()`, so that `"root\n" == "root"` is false.
- `line.strip()` alone on a line. It does nothing unless you store the result.
- Using `parts[3]` without checking `len(parts)`.
- Skipping bad lines without counting them.

## Check yourself

1. What happens to an existing file at the moment you open it with `"w"`?
2. Why is `for line in f` better than `f.read()` for a large log?
3. In the log line, who chooses the username? Who chooses the address?
4. What is the difference between `split(" from ")` and `rsplit(" from ", 1)`?
5. Your program skipped 30% of the lines. What should it say, and what should you do?

## Sources

Composed from the official Python tutorial (reading and writing files) and the documentation of the `csv` module and string methods, Harvard's CS50P notes for week 6, *Automate the Boring Stuff with Python*, 3rd edition (chapters 8 and 10), and the CWE entry on log injection (CWE-117).
