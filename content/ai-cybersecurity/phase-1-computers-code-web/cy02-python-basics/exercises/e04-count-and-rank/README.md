# E04. Count, then rank

**Scenario.** You have a long list of addresses that failed to log in. The question is always the same: who did it most? In Module 1 you used `sort | uniq -c | sort -rn | head`. Now you build that yourself, and it will work for anything: addresses, account names, drinks, web pages.

**Task.** Write two functions.

1. `count(items)` returns a dictionary: each item, and how many times it appears.
2. `rank(counts, top=10)` returns a **list of pairs** `(item, number)`, the biggest number first. When two numbers are equal, put the items in alphabetical order. Return at most `top` pairs.

```text
count(["b", "a", "b"])            gives  {"b": 2, "a": 1}
rank({"b": 2, "a": 1, "c": 2})    gives  [("b", 2), ("c", 2), ("a", 1)]
```

**Hints.** The counting pattern is in lesson 3: `counts.get(item, 0) + 1`. For the order, give `sorted` a `key` that returns `(-number, item)`. `[:top]` keeps the first ones.

Python has a ready-made tool for this, `collections.Counter`. Write your own today. When you know what is inside the tool, you may use it for the rest of your life.

**What if** you left out the alphabetical rule? The report could show equal addresses in a different order each day. Somebody would compare two reports and ask what changed. Nothing did.

**This is a piece of the project.** "Highest first" is exactly this.
