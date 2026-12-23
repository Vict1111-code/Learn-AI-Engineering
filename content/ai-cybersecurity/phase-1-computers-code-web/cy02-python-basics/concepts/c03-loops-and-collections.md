---
id: c03
title: Loops, lists and dictionaries
minutes: 60
---

## Concept

A log has thousands of lines. You need a way to keep many values, and a way to do something with each one.

A **list** keeps values in order. A **for loop** visits them one at a time.

```python
names = ["ngozi", "bello", "chuka"]
for name in names:
    print("Hello,", name)
```

It prints:

```text
Hello, ngozi
Hello, bello
Hello, chuka
```

Read it aloud: *for each name in names, print hello and the name.* The first time round, `name` is `"ngozi"`. Then `"bello"`. Then `"chuka"`. Then the loop ends.

A **dictionary** finds a value by its key, like a phone book: you look up the name and get the number. You do not read it from the start.

```python
phone = {"ngozi": "0801", "bello": "0802"}
print(phone["bello"])
phone["chuka"] = "0803"
print(len(phone))
```

It prints:

```text
0802
3
```

Use a **list** when order matters or when you just have many things. Use a **dictionary** when you want to look something up.

## Deep dive

**Counting starts at 0.** The first item of a list is number 0, and the last is number -1.

```python
ports = [22, 80, 443, 3306]
print(ports[0], ports[-1])
print(ports[1:3])
ports.append(8080)
print(len(ports))
```

It prints:

```text
22 3306
[80, 443]
5
```

`ports[1:3]` takes from number 1 up to, but not including, number 3.

**The adding pattern.** Start with nothing, visit everything, and add as you go. A large part of all programs is this shape:

```python
sizes = [120, 80, 300]
total = 0
for size in sizes:
    total = total + size
print(total)
```

It prints:

```text
500
```

`total = 0` must be *before* the loop. Inside it, the total would go back to zero each time. `total += size` is a shorter way to write the same line.

**The filtering pattern.** Start with an empty list and keep only what you want:

```python
lines = ["ok", "Failed", "ok", "Failed"]
kept = []
for line in lines:
    if line == "Failed":
        kept.append(line)
print(len(kept))
```

It prints:

```text
2
```

**The counting pattern.** This is the most useful one in security work, and it needs a dictionary. The key is the thing. The value is how many times you have seen it.

```python
seen = ["10.0.0.5", "10.0.0.9", "10.0.0.5", "10.0.0.5"]
counts = {}
for address in seen:
    counts[address] = counts.get(address, 0) + 1
print(counts)
```

It prints:

```text
{'10.0.0.5': 3, '10.0.0.9': 1}
```

Look closely at `counts.get(address, 0)`. It means: "give me the count for this address, or 0 if I have never seen it". Then we add 1 and store it back. Without `.get`, the first new address would stop the program with a `KeyError`, because you asked for something that is not there.

Go through it on paper once, with a pen, one round at a time. It takes three minutes, and then you own it.

**Going through a dictionary.** `.items()` gives the key and the value together:

```python
counts = {"10.0.0.5": 3, "10.0.0.9": 1}
for address, n in counts.items():
    print(address, "->", n)
```

It prints:

```text
10.0.0.5 -> 3
10.0.0.9 -> 1
```

**Sorting.** `sorted` gives back a new list in order. To sort by the count, tell it what to look at with `key`:

```python
counts = {"10.0.0.9": 1, "10.0.0.5": 3, "10.0.0.2": 1}

def biggest_first(pair):
    address, n = pair
    return (-n, address)

for address, n in sorted(counts.items(), key=biggest_first):
    print(n, address)
```

It prints:

```text
3 10.0.0.5
1 10.0.0.2
1 10.0.0.9
```

For each pair, the small function answers: "what should I be sorted by?" The minus sign puts big numbers first. When two counts are equal, the address decides, so the order is the same every time you run it. A report whose order changes by itself is a report that people stop trusting.

**`while` loops** repeat as long as something is true. Use one when you do not know how many rounds you need, such as "keep asking until the answer is valid". Always make sure that something inside the loop can end it. If nothing does, it runs for ever. On this page, a program like that is stopped for you after a minute.

**`break` and `continue`.** `break` leaves the loop now. `continue` skips to the next round.

**Do not change a list while you are looping over it.** You will skip items. Build a new list instead.

## Technical example

Who is being attacked? Counting by *address* can miss an attacker who uses hundreds of addresses. So count by *account name* as well, using the same pattern:

```python
attempts = [
    ("root", "203.0.113.9"),
    ("root", "198.51.100.4"),
    ("root", "192.0.2.77"),
    ("ngozi", "192.168.1.20"),
]

def count_by(position):
    counts = {}
    for attempt in attempts:
        key = attempt[position]
        counts[key] = counts.get(key, 0) + 1
    return counts

print("most from one address:", max(count_by(1).values()))
print("most on one account:", max(count_by(0).values()))
```

It prints:

```text
most from one address: 1
most on one account: 3
```

By address, nothing looks wrong: nobody failed more than once. By account, `root` was tried from three different places. The data did not change. The *question* did. In Module 7 you will meet this attack under its real name.

## Real-life scenario

A woman sells drinks at three junctions, with a helper at each. Every evening they send her the sales by phone, and she writes them in a notebook in the order that they arrive. At the end of the month she wants to know which drink sells most, because she can afford to restock only one kind.

```python
sales = [("malt", 12), ("water", 40), ("cola", 25), ("malt", 30), ("water", 15), ("cola", 9)]

totals = {}
for drink, amount in sales:
    totals[drink] = totals.get(drink, 0) + amount

best = max(totals, key=totals.get)
print(totals)
print("Restock:", best)
```

It prints:

```text
{'malt': 42, 'water': 55, 'cola': 34}
Restock: water
```

It is the same four lines that count attackers. You have not learned a security trick. You have learned to count, and that works everywhere.

*What if a helper writes "Malt" and another writes "malt "?* The dictionary treats them as two different drinks, and malt looks like a bad seller. Clean each name first: `drink.strip().lower()`. The computer never tells you about this. It gives you two small numbers, and you make a bad decision with confidence.

*What if she keeps only the totals and throws away the notebook?* When a helper disagrees, nobody can check. Keep the original data and calculate from it. You did the same with evidence in Module 1.

*What if she used a list of totals and looked for "malt" by reading from the top each time?* With three drinks, nobody notices. With three million log lines, it is the difference between two seconds and two hours. A dictionary goes straight to the key.

## Common mistakes

- Setting `total = 0` or `counts = {}` inside the loop.
- `counts[address] += 1` for a new key, which gives `KeyError`. Use `.get(address, 0)`.
- Forgetting that the first item is number 0.
- `list.sort()` returns `None`. Write `sorted(my_list)` when you want a new list.
- `return` with too much indentation: inside the loop, it ends the function in the first round.
- Changing a list while looping over it.

## Check yourself

1. When would you choose a dictionary and not a list?
2. Go through the counting pattern on paper for `["a", "b", "a"]`. What is in `counts` after each round?
3. What goes wrong if `return kept` is indented inside the `for` loop?
4. Why does the sorting function return `(-n, address)` and not only `-n`?
5. Which question would you ask of the log to find an attacker who uses a new address every time?

## Sources

Composed from the official Python tutorial (data structures; looping techniques) and its sorting guide, Harvard's CS50P notes for week 2, and *Automate the Boring Stuff with Python*, 3rd edition (chapters 3, 6 and 7).
