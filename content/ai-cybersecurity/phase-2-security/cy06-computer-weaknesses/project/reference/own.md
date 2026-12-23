# My own computer

I ran `collect.sh` with sudo on my practice machine (Ubuntu 24.04) on 23 December 2026, and wrote my own rules first: which doors do I want, who is a person here, who may be the administrator. Then I ran `audit.py`. The snapshot stays on my computer, because it is a map for a burglar. Here is only what I learned.

| Finding | What it is | What I decided |
| --- | --- | --- |
| an account `ubuntu` in the group sudo | made by the installation of the cloud image, nobody uses it | closed: end date, no keys, out of the group |
| `postgres` can log in | Ubuntu wants it like this for the database | I do not need the database. Removed the package |
| my own account is the administrator without a password | comfortable, made by the installation | sudo asks for a password now |
| a rule for `%admin` | from old versions of Ubuntu, the group does not exist here | left, with a note. The group is empty |
| no copies at all | I had only GitHub | an encrypted USB disk, every Friday |

**What surprised me.** Twelve findings, and I had thought that a new computer has none. Nothing of it was an attack. It was all "somebody made this comfortable".

**What was not a finding, but almost.** The ten programs with a borrowed crown are all on the list of a fresh Ubuntu. I compared them one by one and did not guess.

**What the program cannot see.** It does not know whether my password is good, what is in my browser, or whether a program is already in memory and hides. It reads settings. It does not read minds.
