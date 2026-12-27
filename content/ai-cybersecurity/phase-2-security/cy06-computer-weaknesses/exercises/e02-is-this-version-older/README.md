# E02. Is this version older?

**Scenario.** The old checking program of the clinic says every night: "All programs are new enough." You look into it, and find `if installed < fixed`. Both are texts. So `2.4.9` is "newer" than `2.4.58`. The program has been wrong for two years, and it was always friendly about it.

**The rules** are those of Debian and Ubuntu. A version looks like this:

```text
1:9.6p1-3ubuntu13.4
^ ^     ^
| |     the revision of the distribution: after the LAST hyphen (if there is none: empty)
| the version of the original maker
the epoch: before the FIRST colon (if there is none: 0)
```

Compare the epoch first, as a number. If it is equal, the version of the maker. If this is equal too, the revision. The last two are compared like this, from left to right, until there is a difference:

1. Take the part without digits at the beginning of each (it may be empty). Compare sign by sign. The order is: `~` comes before everything, *even before the end*. Then the end. Then letters. Then all other signs.
2. Take the digits that follow, and compare them as a **number**. No digits count as 0.
3. Again from 1, until both are empty.

**Task.**

1. `compare(a, b)` returns `-1` if `a` is older, `0` if they are equal, `1` if `a` is newer.
2. `needs_update(installed, fixed)` returns `True` if the installed version is older than the repaired one.

**Hints.** Give each sign a number: `~` is -1, the end is 0, a letter is `ord(c)`, everything else is `ord(c) + 256`. `re.match(r"(\D*)(\d*)(.*)", text, re.S)` cuts a text into three parts: no digits, digits, the rest. `itertools.zip_longest(x, y, fillvalue="")` goes over two texts of different length. `"a:b".partition(":")` and `"a-b".rpartition("-")` are useful, and different: what do they give if the sign is not there?

**Why the strange `~`?** `2.0~beta1` is a test version *before* `2.0`. So it must be older, although it is longer.

**What if** you wrote only `[int(x) for x in version.split(".")]`? It is fine for `2.4.58`, and crashes at `9.6p1`. Then somebody catches the error, and returns "all is well".

**Check yourself with the original.** On Ubuntu, in a real terminal: `dpkg --compare-versions 2.4.9 lt 2.4.58 && echo older`.

**This is a piece of the project.** The first rule of your audit program needs it.
