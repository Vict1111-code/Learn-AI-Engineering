# The rules for the server of Hope Clinic

Agreed with Mrs. Bello on 18 January 2027. The same rules, as data, are in `rules.json`. All people, versions and weaknesses here are made up. Real advisories have numbers that begin with CVE or USN.

## What `audit.py` finds

| Rule | `thing` | It is a finding when |
| --- | --- | --- |
| `old-software` | name of the package | an advisory is still open (E02, E03) |
| `open-service` | `21/tcp` | a program listens for *other* computers, and the door is not in `services` |
| `ssh-setting` | `passwordauthentication (everybody)` or `... (User hostco)` | the package `openssh-server` is installed, and the real setting is not the wanted one (E04) |
| `second-root`, `no-password`, `old-account`, `service-login`, `admin-group` | name of the account | see E05 |
| `root-runs` | path | somebody else can change what root runs (E06) |
| `setuid` | path | a borrowed crown that nobody agreed to (E06) |
| `open-secret` | path | others can reach a secret (E06) |
| `sudo-rule` | `chuka: /usr/bin/systemctl` | the command is not agreed (E07) |
| `backup` | `photos: no good copy` | see E08 |

`due` is a date. For `old-software`, it is the date from E03. For all others: the day of the snapshot (`taken`) plus the number of days in `rules.json`. The time `taken` is "now", for everything. The program never looks at the clock of your own computer.

The list is sorted by `due`, then by `rule`, then by `thing`, and each finding is there once.

**Not checked is not good.** If a part of the snapshot is missing, or if `info`, `packages`, `passwd`, `group`, `password_status` or `files` is empty, the program must refuse, and not report a clean computer.

## What must still work after the repair

1. The nurses reach the booking site: `443/tcp`. The program `booking` runs, and can read its secret through its group.
2. `sani` signs in with his key on `22/tcp`, and is the administrator. `ngozi`, `chuka` and `amina` keep their accounts.
3. The database answers only on the server itself: `127.0.0.1:5432`.
4. The X-ray machine sends pictures to `rayview` on `104/tcp`.
5. The backup runs every night: `/opt/backup/backup.sh`, started by root.
6. When the booking site hangs, `chuka` can restart it. Only this.

## What Mrs. Bello told you

- "Nobody uses this FTP any more. I do not even know what it is."
- "On port 8081 there was a test page of HostCo. We stopped working with them in February 2025."
- "`rayview` belongs to the X-ray machine. The maker says that we lose the approval if we update it ourselves. A technician comes on 1 March."
- "All trainees share one account. That was my idea. Was it a bad one?"
- "Nothing special happened at Christmas. We were closed from the 24th to the 1st. Why do you ask?"
