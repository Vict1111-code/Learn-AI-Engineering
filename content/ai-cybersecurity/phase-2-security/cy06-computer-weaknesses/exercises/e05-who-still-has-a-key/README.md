# E05. Who still has a key?

**Scenario.** Mrs. Bello pays the salaries, so she knows who works here. The server knows who can sign in. These two lists have never met. Today, you introduce them to each other.

**The data.** Three texts, as Linux gives them to you:

```text
passwd    ngozi:x:1001:1001:Ngozi Eze,,,:/home/ngozi:/bin/bash        name : x : number : group : ... : home : shell
group     docker:x:999:sani,chuka                                     name : x : number : members with commas
status    hostco L 2023-02-01 0 99999 7 -1                            the output of: sudo passwd -S -a
```

In `status`, the second word is `P` (has a password), `L` (the password is locked) or `NP` (**no password**: everybody can sign in).

An account **can log in** if its shell does *not* end with `/nologin`, `/false` or `/sync`. An empty shell means `/bin/sh`, so it can.

**Task.** `review(passwd, group, status, staff, admins, admin_groups)` returns the sorted list of `(rule, name)`:

| Rule | When |
| --- | --- |
| `second-root` | the number is 0, and the name is not `root` |
| `no-password` | the status is `NP` |
| `service-login` | the number is 1 to 999, and the account can log in |
| `old-account` | the number is 1000 or more, it can log in, and the name is not in `staff` |
| `admin-group` | the person is in one of the `admin_groups`, and is neither in `admins` nor `root` |

- An account can break several rules.
- A person is in a group if the name is among the members, **or** if the group is the *main* group of the account: the fourth part of its line in `passwd` is the number of the group. Report each person only once.
- The number 65534 is `nobody`. Linux needs it. It is not a person.
- A locked password (`L`) changes nothing for `old-account`. Do you remember why?
- Skip empty lines.

**Hints.** `line.split(":")` gives seven parts. `shell.endswith(("/nologin", "/false", "/sync"))` accepts a tuple. The members can be an empty text, and `"".split(",")` gives `[""]`, so filter. A set for the findings, and `sorted` at the end.

**What if** you only looked at the members in `group`? The main group is written in the *other* file. Somebody who wants to hide an administrator puts him exactly there.

**What if** a finding is right, but allowed? On Ubuntu, `postgres` can log in. Then the *agreement* belongs into a file, with a reason. The program stays strict.

**This is a piece of the project.** Five of its rules, in one function.
