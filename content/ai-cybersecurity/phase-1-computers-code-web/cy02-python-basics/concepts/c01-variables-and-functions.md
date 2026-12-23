---
id: c01
title: Variables and functions
minutes: 55
---

## Concept

A program is a list of instructions that Python follows from top to bottom. Two ideas carry almost everything else.

A **variable** is a label you put on a value so that you can use it again.

```python
patients = 14
fee = 3000
print(patients * fee)
```

It prints:

```text
42000
```

Read `patients = 14` from right to left: take the value 14 and put the label `patients` on it. The `=` sign does not mean "is equal to". It means "store".

A **function** is a recipe with a name. You write the steps once and use them as often as you like.

```python
def total_fees(patients, fee):
    return patients * fee

print(total_fees(14, 3000))
print(total_fees(9, 3000))
```

It prints:

```text
42000
27000
```

`def` starts the recipe. The names in brackets are what the recipe needs, called **parameters**. The indented lines are the steps. `return` hands the result back to whoever asked.

## Deep dive

**Every value has a type**, and the type decides what you can do with it.

| Type | Example | Used for |
| --- | --- | --- |
| `int` | `14` | whole numbers |
| `float` | `7.5` | numbers with a decimal point |
| `str` (string) | `"ngozi"` | text, always in quotes |
| `bool` | `True`, `False` | yes or no |

`"5"` and `5` are different things. One is a character and one is a number. This causes more beginner trouble than anything else, because everything that comes from a file or from a person's keyboard arrives as text.

```python
typed = "5"
print(typed + typed)
print(int(typed) + int(typed))
```

It prints:

```text
55
10
```

With text, `+` means "join". `int()` turns text into a whole number, and `str()` does the reverse.

**Two kinds of division.** `/` gives a decimal answer. `//` gives how many whole times it fits, and `%` gives what is left over.

```python
minutes = 135
print(minutes / 60)
print(minutes // 60)
print(minutes % 60)
```

It prints:

```text
2.25
2
15
```

So 135 minutes is 2 hours and 15 minutes. This pair, `//` and `%`, turns seconds into minutes, grams into kilograms and days into weeks.

**Putting values into text.** An **f-string** has an `f` before the quotes, and Python fills in whatever is inside `{ }`.

```python
address = "203.0.113.9"
count = 48
print(f"{address} failed {count} times")
print(f"{address:<16}{count:>5}")
```

It prints:

```text
203.0.113.9 failed 48 times
203.0.113.9        48
```

`:<16` means "use 16 spaces and push the text to the left". `:>5` means "use 5 spaces and push it to the right". That is how you print a neat table, and you will need it in the project.

**`print` and `return` are not the same.** `print` shows something to a person. `return` gives a value back to the program. A function that prints its answer cannot be used by the next function.

```python
def double_shown(n):
    print(n * 2)

def double_given(n):
    return n * 2

x = double_shown(4)
y = double_given(4)
print(x)
print(y)
```

It prints:

```text
8
None
8
```

The first `8` was printed on the way. But `x` is `None`, which means "nothing", because `double_shown` never returned anything. When you see `None` where you expected a value, look for a missing `return`.

**Names inside a function stay inside.** A variable created in a function disappears when the function ends. This is a good thing: two functions can both use the name `count` without disturbing each other. Give a function what it needs through its parameters, and take the answer from `return`.

**Decimal numbers are not exact.** Computers store them in binary, and most decimals do not fit perfectly.

```python
print(0.1 + 0.2)
print(0.1 + 0.2 == 0.3)
```

It prints:

```text
0.30000000000000004
False
```

So never count money in decimals. Count in the smallest unit, such as kobo or cents, with whole numbers, and turn it into naira only when you show it.

## Technical example

A login attack started at second 7801 of the day and ended at second 7939. A person cannot read that. This function can.

```python
def duration(seconds):
    """Turn a number of seconds into text such as '2 min 18 s'."""
    minutes = seconds // 60
    rest = seconds % 60
    return f"{minutes} min {rest} s"

start = 7801
end = 7939
print("The attack lasted", duration(end - start))
```

It prints:

```text
The attack lasted 2 min 18 s
```

The text in triple quotes is a **docstring**. It tells the next person what the function does. That person is usually you, in three weeks.

Notice what the function does *not* do. It does not print, it does not ask anybody for input, and it does not know about attacks. It does one small job. That is why you can test it with one line, and use it tomorrow for something else.

## Real-life scenario

A school bursar works out fees by hand on a calculator: tuition, minus a discount for a second child, plus transport. She does it 300 times each term. Two parents were charged different amounts for the same thing, and there was shouting at the gate.

```python
def term_fee(tuition, siblings, transport):
    discount = 5000 * siblings
    return tuition - discount + transport

print(term_fee(60000, 0, 12000))
print(term_fee(60000, 1, 12000))
```

It prints:

```text
72000
67000
```

Now the rule exists in one place. Everyone with the same situation gets the same answer, and when the discount changes, one line changes.

*What if she had copied the calculation into 300 places instead of a function?* The day the discount changes, she edits 299 of them. The one that she misses is a parent at the gate again.

*What if a parent's transport money was read from a form as the text `"12000"`?* Python stops with an error, because it will not add a number to text. That is annoying and *good*: it refused to guess. Some languages would quietly produce nonsense.

*What if someone passes `-3` siblings?* The function happily *adds* 15,000 to the bill. A function trusts what it is given unless you tell it not to. In security, that trust is where most attacks begin. The next lesson shows how to check.

## Common mistakes

- Forgetting `return`, and getting `None`.
- Forgetting the brackets: `duration` is the recipe itself, and `duration(90)` uses it.
- Joining text and numbers with `+`. Use an f-string.
- Different indentation on lines that belong together. Use four spaces, always.
- Names like `x`, `data2` and `final_final`. A good name is the cheapest comment you will ever write.

## Check yourself

1. What is the difference between `7`, `"7"` and `7.0`?
2. A function prints the right answer, but `result = f(3)` gives `None`. Why?
3. Use `//` and `%` to turn 1,000 grams of rice sold in 300 g bags into full bags and grams left over.
4. Why should a shop count money in kobo and not in decimals of a naira?
5. Predict what `print("3" * 4)` shows. Then try it.

## Sources

Composed from the official Python tutorial (an informal introduction; more control flow tools; floating-point arithmetic), Harvard's CS50P notes for week 0, and *Automate the Boring Stuff with Python*, 3rd edition, by Al Sweigart (chapters 1 and 4).
