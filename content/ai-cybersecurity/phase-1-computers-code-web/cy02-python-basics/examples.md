# Worked examples: small programs that answer real questions

Read the question. Guess how you would do it. Then read the code, and predict what it prints *before* you look.

## Example 1. Technical: which hour is the busiest for attackers?

**The question.** "When should somebody be watching?" The time in a log line looks like `02:14:01`, and it is the third word.

```python
lines = [
    "Jan 13 02:10:01 clinic sshd[1]: Failed password for root from 203.0.113.9 port 1 ssh2",
    "Jan 13 02:44:09 clinic sshd[2]: Failed password for admin from 203.0.113.9 port 2 ssh2",
    "Jan 13 08:04:44 clinic sshd[3]: Failed password for chuka from 192.168.1.24 port 3 ssh2",
]

by_hour = {}
for line in lines:
    time = line.split()[2]
    hour = time.split(":")[0]
    by_hour[hour] = by_hour.get(hour, 0) + 1

for hour in sorted(by_hour):
    print(f"{hour}:00  {'#' * by_hour[hour]}")
```

It prints:

```text
02:00  ##
08:00  #
```

Two cuts, and then the counting pattern. `'#' * 2` gives `##`, so four lines of code also draw a chart.

**What if** the clinic's clock is wrong by five hours? Then your chart is wrong by five hours, and nobody will notice. Always ask which time zone a log uses, and check the clock of the machine that wrote it.

## Example 2. Technical: the same task, before and after functions

**The question.** "Is the password long enough, and is it a well-known one?" Here is a first version:

```python
password = "Password123!"
common = ["password", "123456", "qwerty"]
found = False
for word in common:
    if word in password.lower():
        found = True
if len(password) >= 15:
    if found == False:
        print("ok")
    else:
        print("contains a common password")
else:
    print("too short")
```

It prints:

```text
too short
```

It works for one password. It cannot be tested, and it cannot be used anywhere else. The same idea as a function:

```python
def problem_with(password, common):
    """The first thing wrong with a password, or None if nothing is."""
    if len(password) < 15:
        return "too short"
    for word in common:
        if word in password.lower():
            return "contains a common password"
    return None

common = ["password", "123456", "qwerty"]
for candidate in ["Password123!", "my-password-is-long", "four tired goats sing"]:
    print(candidate, "->", problem_with(candidate, common))
```

It prints:

```text
Password123! -> too short
my-password-is-long -> contains a common password
four tired goats sing -> None
```

Returning early keeps it flat and easy to read: each problem leaves the function at once.

**Why 15?** The American standards body NIST asks for at least 15 characters when a password is the only protection, asks sites to refuse well-known passwords, and says *not* to demand a mixture of capitals, numbers and symbols. `Password123!` follows the old rules perfectly, and it is one of the first things an attacker tries.

**What if** the function printed the password when it was bad? Then the password is now in a log file. Never print, store or send a password that you are checking.

## Example 3. Real life: who has not paid?

**The question.** A class of 30 collects money for a trip. The treasurer has a list of the students, and a file from the bank with the payments. Who should she speak to, quietly?

```python
students = ["ada", "bola", "chidi", "dayo"]
payments = ["bola 5000", "ada 3000", "ada 2000", "", "Dayo 5000"]
price = 5000

paid = {}
skipped = 0
for line in payments:
    parts = line.split()
    if len(parts) != 2:
        skipped += 1
        continue
    name = parts[0].lower()
    paid[name] = paid.get(name, 0) + int(parts[1])

for name in students:
    owes = price - paid.get(name, 0)
    if owes > 0:
        print(name, "owes", owes)
print("Lines I could not read:", skipped)
```

It prints:

```text
chidi owes 5000
Lines I could not read: 1
```

Four quiet traps, all handled: Ada paid in two parts, Dayo is written with a capital letter, one line is empty, and Chidi is not in the payments at all, so `.get(name, 0)` answers 0 instead of stopping.

**What if** she had gone through the *payments* instead of the *students*? Chidi would never appear. To find something that is **missing**, loop over the list of what *should* be there. Security work is the same: loop over the computers that should have sent a log last night, and find the one that is silent.

## Example 4. Technical: a bug that no error message will ever show you

**The question.** "How many different attackers were there?"

```python
addresses = ["203.0.113.9", "203.0.113.9 ", "198.51.100.77"]
print("wrong:", len(set(addresses)))
print("right:", len(set(a.strip() for a in addresses)))
```

It prints:

```text
wrong: 3
right: 2
```

A `set` keeps each value only once, which makes it perfect for "how many different". But one address has a space at the end, and so Python sees three.

**What if** you report three attackers and there are two? Someone spends a morning looking for a person who does not exist. Before you trust any count, print the values with `repr` and look at them.

## Example 5. Real life: a program that fails politely

**The question.** A nurse runs your program and types the wrong file name. What should she see?

```python
def first_line(filename):
    try:
        with open(filename) as f:
            return f.readline().strip()
    except FileNotFoundError:
        return f"I cannot find '{filename}'. Check the name, and that you are in the right folder."

print(first_line("autg.log"))
```

It prints:

```text
I cannot find 'autg.log'. Check the name, and that you are in the right folder.
```

The message says what happened, repeats the name so that she can see her own typing mistake, and says what to do next. She fixes it herself in five seconds, and does not phone you on a Sunday.

**What if** you had written `except:` and returned "file not found" for *everything*? The day the disk is broken, she spends an hour checking her spelling.
