# E01. Read the login log

**Scenario.** Emeka from Kola Pharmacy's IT sends you the login log of jump-01, the computer that staff use to reach
the others. "It is 126 lines. Can a program read it, so that we can ask it questions?" Before you can find an attack,
you need every line as data that a program can count.

**Task.** Write `parse(line)`. For a line that reports a login, it returns a dictionary. For every other line, it
returns `None`.

```text
2027-02-12T22:41:59Z jump-01 sshd[4821]: Accepted password for tunde from 198.51.100.48 port 50122 ssh2
2027-02-12T22:23:40Z jump-01 sshd[8107]: Failed password for invalid user backup from 198.51.100.48 port 44025 ssh2
2027-02-12T20:00:05Z jump-01 sshd[2210]: Accepted publickey for monitor from 10.20.0.5 port 40100 ssh2
```

The first line becomes:

```text
{"time": "2027-02-12T22:41:59Z", "host": "jump-01", "user": "tunde", "ip": "198.51.100.48",
 "ok": True, "method": "password", "invalid": False}
```

- `ok` is `True` for `Accepted` and `False` for `Failed`.
- `method` is `password` or `publickey`.
- `invalid` is `True` when sshd says `invalid user`: the name does not exist on this computer. The `user` is the name
  without the words `invalid user`.
- The address can be IPv4 or IPv6.
- Lines about anything else (`Connection closed`, `pam_unix`, `Disconnected`, an empty line) give `None`, and never
  an error. A log can contain anything.

**Hints.** One regular expression with named groups, `(?P<user>\S+)`, and `re.fullmatch`, or `match` with the whole
line. `(?:invalid user )?` makes the two words optional. Take the address as `\S+`, and the port after it.

**What if** you split the line on spaces and took the word at position 8? Then `invalid user` moves every word two
places, and the program counts the attempt for a user called `user`. A spray against 13 names becomes one name.

**What if** a strange line raised an error? Then the attacker who sends one strange name stops your whole hunt.

**This is a piece of the project.** `hunt.py` starts with exactly this function.
