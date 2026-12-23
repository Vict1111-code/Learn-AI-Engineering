---
id: c03
title: Finding and filtering
minutes: 50
---

## Concept

Real evidence is long. A server can write a million log lines in a day. You never read them all. You **filter**: keep the few lines that matter, then count them.

Two tools find things:

- `grep` looks **inside** files for lines that match some text.
- `find` looks **for** files by name, type, size or permission.

And one symbol connects everything: the **pipe**, `|`. It takes the output of the command on its left and gives it to the command on its right.

```bash
printf 'ok\nFailed\nok\nFailed\n' > log.txt
grep Failed log.txt | wc -l
```

It prints:

```text
2
```

`grep` kept the matching lines. `wc -l` counted them. Neither tool is clever on its own. Together they answered a question.

## Deep dive

**Streams.** Every command has three channels. **Standard input** is what flows in. **Standard output** is normal results. **Standard error** is complaints. A pipe carries only standard output, so error messages still reach your screen. `2>/dev/null` throws the errors away. Use it when you already know what they will say, never to hide a problem you have not understood.

**The filter toolbox.**

| Command | Job |
| --- | --- |
| `grep text file` | keep matching lines |
| `grep -v text` | keep lines that do **not** match |
| `grep -i`, `-c`, `-r` | ignore case; count; search a whole folder |
| `grep -oE 'pattern'` | print only the part that matched |
| `cut -d' ' -f3` | keep column 3, where columns are separated by a space |
| `sort`, `sort -rn` | put in order; by number, biggest first |
| `uniq -c` | join repeated neighbours and count them |
| `head -n 5`, `tail -n 5` | first five; last five |
| `wc -l` | count lines |

**The most useful line in this module.** To rank anything, use these four steps in this order:

```text
sort  |  uniq -c  |  sort -rn  |  head
```

The first `sort` puts equal lines next to each other. `uniq -c` joins them and counts. It only compares *neighbours*, which is why the first sort is needed. The second sort puts the biggest count on top. `head` keeps the top few. "Which address attacked us most?", "which page is slowest?" and "which product sells most?" are all this same line.

**Patterns.** `grep` understands small patterns called **regular expressions**. With `-E`:

| Pattern | Means |
| --- | --- |
| `^Jan` | the line starts with Jan |
| `ssh2$` | the line ends with ssh2 |
| `[0-9]+` | one or more digits |
| `cat\|dog` | cat or dog |
| `\.` | a real dot. A plain `.` means "any character" |

So an address like `10.0.0.5` is `[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+`: four groups of digits with dots between.

**Finding files.** `find` starts in a folder and walks through everything below it:

- `find . -name '*.log'` : by name. Quote the star, so that `find` receives it and not the shell.
- `find . -type d` : folders only.
- `find . -size +10M` : bigger than 10 MB.
- `find . -perm -4000` : a special permission you will meet in the next lesson.

## Technical example

Here is a login log from a Linux server. Each failed attempt records the name that was tried and where it came from.

```bash
cat > auth.log <<'LOG'
Jan 10 02:14:01 clinic sshd[911]: Failed password for root from 203.0.113.9 port 51022 ssh2
Jan 10 02:14:03 clinic sshd[911]: Failed password for root from 203.0.113.9 port 51024 ssh2
Jan 10 02:14:05 clinic sshd[911]: Failed password for admin from 203.0.113.9 port 51027 ssh2
Jan 10 08:01:44 clinic sshd[960]: Failed password for ngozi from 192.168.1.20 port 40112 ssh2
Jan 10 08:01:52 clinic sshd[960]: Accepted password for ngozi from 192.168.1.20 port 40112 ssh2
LOG
grep "Failed password" auth.log | grep -oE '[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+' | sort | uniq -c | sort -rn
```

It prints:

```text
      3 203.0.113.9
      1 192.168.1.20
```

Build a line like this one step at a time. Run the first command alone and look. Add the next part and look again. If the result is wrong, you will know exactly which step did it.

Now read the result as a person. The first address failed three times in four seconds, at 2 in the morning, on the names `root` and `admin`. That is a program guessing passwords. The second failed once at 8 a.m. and then succeeded eight seconds later. That is Ngozi mistyping her password. **The count alone does not tell you which is which. The time, the names and the outcome do.**

## Real-life scenario

A man runs a small shop where people pay by transfer. His phone exports the month's alerts as a text file with 900 lines. He believes one customer has been sending fake transfer screenshots. He needs to know which payments from "Musa" really arrived.

```bash
cat > alerts.txt <<'A'
CREDIT 5000 MUSA IBRAHIM 03-Jan
CREDIT 1200 ADA OKON 03-Jan
DEBIT 700 POS CHARGE 04-Jan
CREDIT 2500 MUSA IBRAHIM 09-Jan
A
grep CREDIT alerts.txt | grep MUSA | cut -d' ' -f2,5
```

It prints:

```text
5000 03-Jan
2500 09-Jan
```

Two payments, with dates, in a second. If Musa shows him five screenshots, three of them need explaining.

*What if he had searched for "Musa"?* Nothing would have matched, because the file says `MUSA`. No results does not mean no evidence. Try `grep -i` before you conclude anything.

*What if he forgot the first `sort` before `uniq -c`?* The same name would appear several times with small counts, and the biggest number might be wrong. No error is shown. Quiet mistakes like this are the dangerous ones, so check your method on a small file whose answer you can count by hand.

*What if an attacker knows you count failures by address?* They spread the guesses over hundreds of addresses, one or two each, and your list shows nothing. In Module 7 you will count by *account name* as well.

## Common mistakes

- `uniq` without `sort` before it.
- Forgetting that a `.` in a pattern means "any character".
- `find . -name *.log` without quotes: the shell replaces the star first and `find` gets the wrong thing.
- Reading zero results as proof that nothing happened.
- Writing a six-step pipe at once instead of building it up.

## Check yourself

1. In your own words, what does `|` do?
2. Why must `sort` come before `uniq -c`?
3. Write a command that counts the lines in `web.log` that do **not** contain `200`.
4. `grep` finds text inside files. What does `find` do?
5. In the log above, what evidence says the second address is a person and not an attacker?

## Sources

Composed from MIT's *Missing Semester* (the shell lecture), *The Linux Command Line* by William Shotts (chapters on redirection, searching for files, regular expressions and text processing), and the GNU grep and findutils manuals.
