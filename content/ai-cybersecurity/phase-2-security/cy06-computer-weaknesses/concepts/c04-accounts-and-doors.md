---
id: c04
title: Accounts and doors
minutes: 60
---

## Concept

The easiest way into a house is with the key. There is no broken glass, no alarm, and the neighbours say hello.

It is the same with computers. Whoever has a name and a password does not have to *break in*. He **logs in**. All the programs work as they should, and the log shows a normal visit.

So for each computer, you must be able to answer three questions, at any time, without long thinking:

1. **Which accounts exist**, and which person belongs to each of them?
2. **How can each of them get in**: at the keyboard, over the network, with a password, with a key?
3. **Who takes the key back** when somebody leaves?

The third question is where most organisations fail. New people get their account on the first day, because otherwise they cannot work. When somebody leaves, nothing stops working. So nobody notices what was forgotten.

## Deep dive

**How attackers get passwords.** They seldom "crack" anything at the door. There are three ordinary ways:

- **Reuse** ("credential stuffing"). A web shop loses its list. People had the same password at work. Programs try the whole list everywhere else.
- **Spraying.** Not many passwords for one person, but *one* very common password for *every* person. `Summer2027!` fits somewhere. Nobody is locked out, because each account sees only one wrong attempt.
- **Asking.** A message that looks like the computer department.

Why does spraying work so well? Look at it from the side of the lock:

```python
people, passwords_tried = 400, 3
lock_after = 5
share_with_bad_password = 0.01                    # an assumption: 1 person in 100

print("wrong attempts per account:", passwords_tried, "-> locked:", passwords_tried >= lock_after)
print("accounts that open:", round(people * share_with_bad_password))
```

It prints:

```text
wrong attempts per account: 3 -> locked: False
accounts that open: 4
```

The lock is working perfectly, and four doors are open. So you do not only need a lock. You need to make the bad password *impossible*, and you need a second thing besides the password.

**What helps, in this order:**

1. **A second factor (MFA)** for everything that can be reached from outside. A password alone is then not enough. The best kind is a *passkey* or a small hardware key, because it cannot be typed into a false page.
2. **For servers: keys instead of passwords.** An SSH key is a very long secret that nobody can guess. Protect it with a passphrase, and never copy it to another person.
3. **A list of forbidden passwords.** The current guideline of NIST says: long is important (at least 15 characters if there is no second factor), compare new ones with a list of common and stolen ones, and do *not* force people to change them every 90 days or to use a special sign. Such rules create `Summer2027!`.
4. **A password manager**, so that a different password for each place is possible for humans.

**Reading the list of accounts.** On Linux, `/etc/passwd` has one line for each account, with seven parts. (There are no passwords in it any more. The name is history.)

```text
ngozi:x:1001:1001:Ngozi Eze,,,:/home/ngozi:/bin/bash
name :  : number  : full name  : home       : first program (shell)
```

Four things are interesting:

- **The number (UID).** `0` is the administrator, *whatever the name is*. Two accounts with the number 0 are two administrators.
- **1 to 999** are accounts for programs, not for people. A program does not log in. Its shell should be `/usr/sbin/nologin` or `/bin/false`.
- **1000 and more** are people. For each one, there must be a real person who works here today.
- **The shell.** If it is empty, Linux takes `/bin/sh`. Empty does *not* mean "no login".

```python
PASSWD = """\
root:x:0:0:root:/root:/bin/bash
www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin
postgres:x:114:120:PostgreSQL:/var/lib/postgresql:/bin/bash
ngozi:x:1001:1001:Ngozi Eze,,,:/home/ngozi:/bin/bash
hostco:x:1002:1002:support:/home/hostco:
helper:x:0:0::/home/helper:/bin/sh
"""
WORKING_HERE = {"ngozi"}

for line in PASSWD.splitlines():
    name, _, uid, _, _, _, shell = line.split(":")
    uid, can_log_in = int(uid), not shell.endswith(("/nologin", "/false"))
    if uid == 0 and name != "root":
        print(f"{name}: a second administrator")
    elif 0 < uid < 1000 and can_log_in:
        print(f"{name}: a program that can log in")
    elif uid >= 1000 and can_log_in and name not in WORKING_HERE:
        print(f"{name}: who is this?")
```

It prints:

```text
postgres: a program that can log in
hostco: who is this?
helper: a second administrator
```

`helper` is the most serious one. No normal installation creates a second account with the number 0. Either somebody was very lazy, or somebody was here. (`postgres` is normal on Ubuntu, because the makers want it so. That does not mean that you need it. Ask, decide, and write it down.)

**"Locked" is a trap.** `sudo passwd -l hostco` locks the *password*. If there is an SSH key in `/home/hostco/.ssh/authorized_keys`, he still comes in. To close an account really: end its sessions, set an end date (`sudo usermod --expiredate 1 hostco`), remove its keys, and look at the jobs that belong to it.

**The door itself: SSH.** Three settings matter most:

```text
PasswordAuthentication no        only keys, nobody can guess
PermitRootLogin no               first be a person, then become the administrator
AllowUsers sani                  everybody else does not even get a question
```

And now a trap that has surprised many experienced people. In this file, for each setting, **the first value wins**, and not the last. On Ubuntu, the main file begins with a line that reads *other* files first:

```python
FILES_IN_READING_ORDER = """\
# /etc/ssh/sshd_config.d/50-cloud-init.conf
PasswordAuthentication yes
# /etc/ssh/sshd_config
PermitRootLogin no
PasswordAuthentication no
"""
settings = {}
for line in FILES_IN_READING_ORDER.splitlines():
    if line.strip() and not line.startswith("#"):
        keyword, value = line.split(None, 1)
        settings.setdefault(keyword.lower(), value)          # the first one stays

print(settings)
```

It prints:

```text
{'passwordauthentication': 'yes', 'permitrootlogin': 'no'}
```

Somebody wrote `PasswordAuthentication no` into the main file, looked at it twice, was satisfied, and went home. The door still accepts passwords. So never look only at the file. **Ask the program itself**: `sudo sshd -T | grep -i password`. This is a good rule for all settings: *check the effect and not the intention.*

**One warning before you change the door.** Keep your present session open. Open a *second* one to test the change. If it fails, you still stand inside. People who close the first window first drive to the computer centre at night.

**Service accounts.** Programs need passwords too, for the database for example. These passwords never change, nobody has a second factor for them, and they are often in a file that everybody can read. Give each program its own account, with few rights, and treat its secret as you learned in Module 3.

## Technical example

The first weekly check of accounts at a clinic. Two lists are compared: who *has* an account, and who *works here*. It is the same comparison as in Module 2, with sets, and it is one of the most useful programs you will ever write:

```python
accounts = {"ngozi", "chuka", "amina", "hostco", "trainee1", "bello"}
staff_today = {"ngozi", "chuka", "amina", "bello", "musa"}

print("has an account, does not work here:", sorted(accounts - staff_today))
print("works here, has no account:        ", sorted(staff_today - accounts))
```

It prints:

```text
has an account, does not work here: ['hostco', 'trainee1']
works here, has no account:         ['musa']
```

The first line is a security question. The second is an interesting one too. How does Musa work? Perhaps with the password of Amina.

*What if the list of the staff is old?* Then the check says "all is well". The list must come from the person who pays the salaries. She always knows who works here.

*What if `trainee1` is needed, "because every trainee uses it"?* Then nobody will ever know who did something. One person, one account, one end date.

## Real-life scenario

In May 2021, the greatest pipeline for fuel on the east coast of the United States stood still for days. People stood in lines at petrol stations. The company was called Colonial Pipeline.

*How did the attackers get in?* According to the head of the company and the investigators: with a user name and a password for an old VPN access. The account was not in use any more. But it still worked. It was even a complicated password. But it was found later in a collection of stolen passwords, so somebody had probably used it in a second place. There was no second factor.

*Which of the three questions was not answered?* All three.

*Would a longer password have helped?* No. It was not guessed. *What if there had been a second factor?* The password alone would have opened nothing.

*What if somebody had compared two lists, once a month?* The account would have been gone.

*What did it cost?* A ransom of about 4.4 million dollars, a part of which the police later got back, and a week without fuel for many people. The check above has two lines.

*And how did they notice it?* An employee found the note with the demand for money, early in the morning. The attackers had already been there for more than a week.

## Common mistakes

- Accounts "for later", "for all", "for tests".
- Locking the password, and forgetting the SSH key.
- Reading the settings file instead of asking the program.
- Changing the door while standing outside.
- A second factor for the staff, and none for the administrators, "because it takes so long".
- Forcing people to change their password every month.
- The company that installed the server still has its account, four years later.

## Check yourself

1. Why does a lock after five attempts not stop spraying?
2. What is the difference between "the password is locked" and "the account is closed"?
3. An account has the number 0 and the name `helper`. What do you think, and what do you do first?
4. The file says `PasswordAuthentication no`. Why is this not enough for your report?
5. Who in an organisation knows best who has left?

## Sources

Composed from NIST SP 800-63B-4 (passwords), the manual pages `passwd`, `usermod` and `sshd_config`, the MITRE ATT&CK page on brute force, and the testimony of the head of Colonial Pipeline before the US Senate and the statements of the investigators (2021). The numbers for spraying are an example.
