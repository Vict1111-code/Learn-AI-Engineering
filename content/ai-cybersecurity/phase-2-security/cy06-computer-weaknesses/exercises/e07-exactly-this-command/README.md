# E07. Exactly this command

**Scenario.** Chuka restarts the booking site when it hangs. Four years ago, somebody gave him a rule for this. It is one line, and it looks harmless. You read it a second time, and get up to close the door.

**The data.** The lines of a `sudoers` file:

```text
# people
Defaults  env_reset
chuka  ALL=(root) /usr/bin/systemctl restart booking.service, /usr/bin/systemctl status booking.service
%sudo  ALL=(ALL:ALL) ALL
amina  ALL=(ALL) NOPASSWD: /opt/tools/*
```

*Who, on which computer = (as whom) marks: commands with commas between them.* `%sudo` is a group. The part in brackets can be missing. Marks such as `NOPASSWD:` or `SETENV:` stand before a command, in large letters with a colon. There can be several.

**Task.** `review(text, agreed)` returns the sorted list of `(who, command, reason)` for every command that is not agreed. `agreed` is a dictionary: `{"chuka": ["/usr/bin/systemctl restart booking.service"], "%sudo": ["ALL"]}`. A command is agreed only if it is **exactly** on the list of this person.

The reason is the first line that fits:

| Reason | When the command |
| --- | --- |
| `exception` | begins with `!` |
| `everything` | is `ALL` |
| `pattern` | contains `*`, `?` or `[` |
| `no full path` | does not begin with `/` |
| `any arguments` | is only a program, without arguments |
| `not agreed` | all others |

- Skip empty lines, comments and lines that begin with `Defaults`.
- Several spaces between words count as one.
- Marks are not part of the command.
- The same finding twice is reported once.

**Hints.** First separate who from the rest: `line.split(None, 1)`. Then `rest.split("=", 1)[1]`, but look: a command may contain a `=` too, so only the first one counts. The brackets: `re.sub(r"^\([^)]*\)\s*", "", text)`. The marks: `re.sub(r"^([A-Z_]+:\s*)+", "", command)`. `" ".join(command.split())` tidies up spaces.

**Why is "any arguments" a finding?** In this file, `/usr/bin/systemctl` without arguments means: with *all* arguments. If somebody really should use a program without any, you write `""` after it.

**Why is an exception a finding?** `ALL, !/usr/bin/passwd` says: everything, except this. He copies the program to another name, and the exception does not fit any more. The manual of sudo itself warns about it.

**What if** you wrote a list of *dangerous* programs? You would have to know them all. This function knows only what is *good*.

**This is a piece of the project.** The rule `sudo-rule`.
