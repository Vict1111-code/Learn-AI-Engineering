# E07. Copy only the evidence

**Scenario.** The log has 200,000 lines. The police officer who takes your report wants only the lines about one address, in one small file. And she wants to know how many there are, so that nobody can say later that a line is missing.

**Task.** Write `copy_matching(source, target, word)`:

- Read the file `source`. Write every line that contains `word` to the file `target`, unchanged and in the same order.
- Return how many lines you copied.
- If `source` does not exist, return `None`, and do **not** create `target`.
- If `target` already exists, do not touch it. Raise a `FileExistsError`. Evidence is never overwritten.
- A damaged character must not stop you: open with `encoding="utf-8", errors="replace"`.

**Hints.** `open(target, "x")` creates a new file and raises `FileExistsError` by itself if the file is already there. That is safer than checking first and then writing, because nothing can happen in between. You can open two files with one `with`: `with open(a) as f, open(b, "x") as g:`. Think about which one is opened first.

**What if** you search for `203.0.113.9` and the log also contains `203.0.113.90`? The text is inside it, so those lines are copied as well, and an innocent address is in the police report. Your caller can prevent it by searching for `" 203.0.113.9 "`, with a space on each side. Write that in your docstring.

**This is a piece of the project.** Your program reads a file that the user names, and must fail politely.
