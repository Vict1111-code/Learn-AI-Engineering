# E06. Read one log line, even a nasty one

**Scenario.** Everything in your report depends on one small function: it takes a line and says what happened, to which account, and from where. If this function can be fooled, the whole report lies.

**Task.** Write `read_line(line)`. For a login line, return a dictionary:

```text
Jan 13 02:10:11 clinic sshd[701]: Failed password for root from 203.0.113.9 port 50112 ssh2

{"result": "failed", "user": "root", "address": "203.0.113.9"}
```

- `result` is `"failed"` or `"accepted"`. Look for `Failed password for ` and `Accepted password for `.
- A name that does not exist on the server is written as `invalid user test`. The user is then `test`.
- For **any other line**, return `None`: empty lines, other messages, and half lines such as `Jan 13 02:10:19 clinic sshd[701]: Failed password for root fr`.

**The nasty part.** The attacker chooses the username. He can choose `x from 192.168.1.20`:

```text
Failed password for invalid user x from 192.168.1.20 from 203.0.113.9 port 50112 ssh2
```

The real address is `203.0.113.9`, and the user is `x from 192.168.1.20`.

**Hints.** Cut the line after `password for `, and work with the second half. Then cut at the **last** ` from `, with `rsplit(" from ", 1)`. The part after it must look like `203.0.113.9 port 50112 ssh2`: check that there are at least two words, and that the second one is `port`. Before you use item 1 of a list, check that it has two items.

**What if** you used `split(" from ")[1]`? Every normal line works, and all your friends say that it is finished. Then an attacker makes your report blame a nurse.

**This is a piece of the project.** It is the heart of it. Copy it straight in.
