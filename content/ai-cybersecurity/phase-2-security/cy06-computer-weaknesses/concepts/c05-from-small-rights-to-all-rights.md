---
id: c05
title: From small rights to all rights
minutes: 60
---

## Concept

Somebody is inside. Perhaps through an old program, perhaps with the password of a nurse. Is this the end?

It depends on what he finds. If every ordinary account can become the administrator with one small trick, then the whole computer had only one wall, and it has fallen. If an ordinary account stays an ordinary account, then he stands in a small room, and you have time.

The rule behind it has a name: **least privilege**. *Every person and every program gets exactly the rights that it needs for its work, and no more.* It sounds like mistrust. It is the opposite. It protects Ngozi: if somebody steals her account, he can do little with it, and nobody can say that *she* deleted the database.

This lesson is about the places where ordinary rights silently become all rights. There are only a few kinds, they are always the same, and a program can find almost all of them. You will write it.

## Deep dive

**One idea explains all of them.** *Something that runs with high rights uses something that somebody with low rights can change.* Whoever can change the recipe decides what the cook cooks.

### 1. Files that the administrator runs, and others can change

Every night, a job runs as root: `/opt/backup/backup.sh`. Everybody may write to this file. Then everybody decides what root does tonight.

It is not enough to look at the file. **Whoever may write in a folder can replace every file in it**, even if the file itself is perfectly protected. He moves the old one away, and puts his own there, with the same name. So check the *whole path*, up to `/`:

```python
from pathlib import PurePosixPath

RIGHTS = {   # path: (owner, rights)
    "/": ("root", "755"), "/opt": ("root", "755"), "/opt/backup": ("root", "777"), "/opt/backup/backup.sh": ("root", "755"),
}

def places(path):
    p = PurePosixPath(path)
    return [str(p), *(str(parent) for parent in p.parents)]

for place in places("/opt/backup/backup.sh"):
    owner, rights = RIGHTS[place]
    others_may_write = int(rights, 8) & 0o022 != 0
    print(f"{place:<24} {owner} {rights}  {'<- somebody else can change this' if others_may_write or owner != 'root' else 'fine'}")
```

It prints:

```text
/opt/backup/backup.sh    root 755  fine
/opt/backup              root 777  <- somebody else can change this
/opt                     root 755  fine
/                        root 755  fine
```

The number `0o022` is a mask. In Module 1, you learned that `2` means "may write". `0o022` asks for the `2` of the group and the `2` of all others in one step.

### 2. Programs with a borrowed crown (setuid)

Some programs must do something that the user may not do. To change your password, `passwd` must write into a file that belongs to root. So the program has a special mark, **setuid**, and runs with the rights of its *owner*, whoever starts it. `ls -l` shows an `s` instead of an `x`, and the number has four digits and begins with a 4:

```bash
# in a real terminal
find / -xdev -perm -4000 -type f 2>/dev/null
```

A fresh Ubuntu has about ten of these, and they are written with great care. Everything else on this list needs a reason. Compare the list with one from a fresh system. The *difference* is what you look at.

### 3. sudo rules with a hole

`sudo` lets certain people run certain commands as root. It is an excellent tool. A good rule names one command, exactly, with its full path and its arguments:

```text
chuka ALL=(root) /usr/bin/systemctl restart booking.service
```

And these are the usual bad ones:

| Rule | Why it gives more than you think |
| --- | --- |
| `chuka ALL=(ALL) ALL` | everything |
| `... NOPASSWD: ALL` | everything, and not even a question |
| `... /usr/bin/systemctl` | without arguments in the rule, *all* arguments are allowed |
| `... /opt/scripts/*` | the star also fits things that you did not think of |
| `... ALL, !/usr/bin/passwd` | "everything except": there is always another way |
| `... /usr/bin/vim /etc/hosts` | many programs can start other programs, and then these run as root too |

The last one surprises most people. Editors, viewers and many tools have a function to run something else. You do not need a list of these programs. You need the opposite: a **short list of allowed rules**, agreed with a human. Everything else is a finding.

And one more question for each good rule: who can change the program that is named in it? (See number 1.)

### 4. Groups that are secretly the administrator

Being in the group `sudo` is honest: everybody knows what it means. But whoever is in the group `docker` can start a container that sees the whole disk, and has all rights as well. The same is true for `lxd` and `disk`. Read the list of members of these groups as if it said "administrators".

### 5. Secrets that everybody can read

The settings of the booking site contain the password for the database. The file has the rights `644`. Every account on this computer can read it, also the one that belongs to the web server. For files with secrets, others get nothing: `640` or `600`.

### The same idea for a whole organisation

In companies with Windows, one or two central computers know all accounts and all rights. They are called **domain controllers**. Whoever controls them controls everything. The path to them is usually the same story again, only with computers instead of files:

*The administrator of the whole domain helps a nurse, and signs in to her computer. His access now exists on this computer. Whoever sits in it waits for exactly this moment.*

The answer is called **tiers**, or levels:

- **Level 0**: the domain controllers and everything that can control them.
- **Level 1**: the servers.
- **Level 2**: the computers of the people.

The rule is short: *an account of a high level never signs in to a computer of a lower level.* So one person has two or three accounts. It is a nuisance, and it is the most effective wall there is. And the local administrator password must be different on each computer. Windows can do this by itself (it is called LAPS). If it is the same everywhere, one opened computer opens them all.

## Technical example

Which sudo rules are good? We do not look for bad signs. We look whether the rule is *exactly* on the agreed list:

```python
AGREED = {("chuka", "/usr/bin/systemctl restart booking.service")}
RULES = """\
Defaults env_reset
chuka ALL=(root) /usr/bin/systemctl restart booking.service
chuka ALL=(root) /usr/bin/systemctl
amina ALL=(ALL) NOPASSWD: ALL
"""
for line in RULES.splitlines():
    if not line.strip() or line.startswith(("#", "Defaults")):
        continue
    who, rest = line.split(None, 1)
    command = rest.split(")", 1)[1].replace("NOPASSWD:", "").strip()
    print(f"{who:<6} {command:<48} {'agreed' if (who, command) in AGREED else 'FINDING'}")
```

It prints:

```text
chuka  /usr/bin/systemctl restart booking.service       agreed
chuka  /usr/bin/systemctl                               FINDING
amina  ALL                                              FINDING
```

The second rule looks almost like the first, and is even shorter. But it allows *every* command of `systemctl`, for every service. For a human eye at five in the afternoon, both are "the thing with systemctl".

*What if you made a list of dangerous commands instead?* You would have to know all programs of the world. *What if somebody needs a new rule?* He asks, you both think for a minute, and it goes on the list. This minute is the whole security.

## Real-life scenario

A school has a server. The caretaker, Mr. Dike, must restart the program for the door locks when it hangs. The technician is in a hurry, and gives him administrator rights "for the moment". This was three years ago.

Mr. Dike uses his email password for everything. One day, it is in a stolen list.

*What if he had only the one command?* Somebody signs in as Mr. Dike, and can restart the door locks. Annoying. He sees nothing else, changes nothing, and finds no way on.

*What happened instead?* Somebody signed in as Mr. Dike, and was the administrator. He saw the marks, the addresses and the health notes of 900 children.

*Was it the fault of Mr. Dike?* No. He never wanted these rights. He did not even know that he had them. Rights that nobody needs are a danger for the person who has them.

*How long would the exact rule have taken?* Ten minutes, instead of one. *How would they have found it later?* With one line: "Who is in the group sudo?" It had been in every monthly list, if there had been a monthly list.

## Common mistakes

- Checking the file and not the folders above it.
- "For the moment."
- `chmod 777`, because then it works. It works for everybody.
- A list of forbidden commands instead of a list of allowed ones.
- Forgetting `docker` when you look for administrators.
- The administrator reads his email with his administrator account.
- Taking rights away without asking what the person needs. Then he finds another way, and you do not know it.

## Check yourself

1. The file `/opt/tools/clean.sh` belongs to root and has the rights 755. What else must you check?
2. Why is setuid needed at all? Name an example.
3. Explain to Mrs. Bello why "she can only use the editor as administrator" is the same as "she can do everything".
4. Why does an administrator need two accounts?
5. Least privilege sounds like mistrust. How do you explain to Ngozi that it protects *her*?

## Sources

Composed from the manual pages `sudoers`, `chmod` and `find`, the Docker documentation (security of the docker group), Microsoft's documentation of the tier model and of Windows LAPS, and the MITRE ATT&CK tactic *Privilege Escalation*. The school is invented.
