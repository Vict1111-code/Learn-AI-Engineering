# Worked examples: five looks at a computer

In each example, everything works. Nobody has complained. Read the facts first, and decide what *you* would do, before you read on.

## Example 1. Technical: the scanner says "critical"

**The facts.** A company sends its report. "OpenSSH 9.6p1: **critical**. Repaired in 9.8." The nephew wants to install 9.8 by hand, from the internet, tonight. You look at the server:

```python
installed = "1:9.6p1-3ubuntu13.13"
from_the_original_maker = "9.8"
from_ubuntu = "1:9.6p1-3ubuntu13.4"              # the version in Ubuntu's own message (example)

number = lambda version: int(version.rsplit(".", 1)[1])
print("compared with the maker:  ", "too old" if installed.split(":")[1] < from_the_original_maker else "fine")
print("compared with Ubuntu:     ", "fine" if number(installed) >= number(from_ubuntu) else "too old")
```

It prints:

```text
compared with the maker:   too old
compared with Ubuntu:      fine
```

**Who is right?** The report compares with the wrong number. Ubuntu has built the repair into the old version. The part at the end says it: 13 is more than 4.

**What if** the nephew installs 9.8 by hand? From this day, Ubuntu's updates no longer reach this program. In a year, it is really too old, and nobody knows it. A repair for a problem that did not exist has created one.

**What do you write back?** Not "your tool is bad". But: "We have version ...13.13. According to Ubuntu's message, the repair is in since ...13.4. Please correct the line." Friendly, with a source.

## Example 2. Real life: "We closed the account"

**The facts.** The bookkeeper left in autumn. The nephew says: "I closed her account on the same day." He shows you the line, and is right: there is an `L`, and `L` means *locked*.

```python
status = "grace L 2026-10-30 0 99999 7 -1"
passwd = "grace:x:1009:1009:Grace,,,:/home/grace:/bin/bash"
files_of_grace = ["/home/grace/.ssh/authorized_keys", "/var/spool/cron/crontabs/grace"]

ways_in = []
if status.split()[1] != "L":
    ways_in.append("password")
if not passwd.endswith(("/nologin", "/false")) and any("authorized_keys" in f for f in files_of_grace):
    ways_in.append("SSH key")
if any("crontabs" in f for f in files_of_grace):
    ways_in.append("a job that still runs every night")
print("ways in:", ways_in)
```

It prints:

```text
ways in: ['SSH key', 'a job that still runs every night']
```

**What happened?** He took away the key for the front door. She still has the one for the back door, and a clock in the cellar works for her.

**Is Grace dangerous?** Probably not. She is a nice person who has forgotten all this. But her laptop was stolen last week, and the key is on it.

**What if** there were a list for the last day of work? Key, badge, account, SSH key, jobs, email, the password of the shared mailbox. Ten lines, once written. Then "closed" means *closed*.

## Example 3. Technical: the perfect script in the open folder

**The facts.** A job of root cleans up old files. You check the script with great care:

```python
FACTS = {"/srv": ("root", 0o755), "/srv/tools": ("deploy", 0o755), "/srv/tools/clean.sh": ("root", 0o700)}

owner, rights = FACTS["/srv/tools/clean.sh"]
print(f"the script: {owner} {rights:o}")
for path, (owner, rights) in FACTS.items():
    trusted = owner == "root" and rights & 0o022 == 0
    print(f"{path:<22} {'only root' if trusted else 'the account ' + owner + ' decides here'}")
```

It prints:

```text
the script: root 700
/srv                   only root
/srv/tools             the account deploy decides here
/srv/tools/clean.sh    only root
```

**What do you see?** Nobody but root can read or change the script. It is perfect. But the folder belongs to `deploy`. This account can rename the perfect script, and put another file with the same name in its place. Tonight, root runs that one.

**The repair** is one command, `sudo chown root:root /srv/tools`. The *question* takes longer: why does the folder belong to `deploy`? Because the website is installed there. So the two things do not belong together. The script moves to `/usr/local/sbin`.

**What if** you only repair the owner, and do not ask? Next Tuesday, the installation of the website fails, somebody writes `chmod 777`, and it "works again".

## Example 4. Real life: two patients, one bed

**The question.** You have one evening. Two repairs are due. Which one first?

- **A**: a hole in the web server. Severity 7.5. It is on the list of holes that attackers use now. Everybody on the internet can reach it.
- **B**: a hole in the program that opens PDF files at the reception. Severity 9.8. Nobody has seen an attack yet.

**The answer:** A. The number of B is greater, but it answers a different question. B is a very bad illness that nobody in the country has. A is a normal illness, and the whole street is coughing.

**What if** there is time for both? Then A, *test*, and then B. If you do both at once and the booking site is gone, you do not know why.

**What if** B is at the reception, where 40 PDF files from strangers arrive every day? Now you know something that no list knows. You may put B first, if you write down why. The rule helps you to think. It does not think for you.

## Example 5. Real life: a plan that respects people

**The facts.** The folder with the photos of all patients can be read by everybody on the server. Here are two plans:

> **Plan 1.** Friday, 16:45: chmod 700. Done.

> **Plan 2.** *Before:* ask who needs the photos (the two doctors, and the program for the website of Dr. Eze). Save the present rights: `getfacl -R /srv/photos > rights.txt`. Tell the doctors. *Tuesday, 18:30:* new group `photos` with the two doctors, `chgrp -R photos`, folders 750 and files 640. *Test:* Dr. Eze opens yesterday's photo. Ngozi cannot. *Way back:* `setfacl --restore=rights.txt`. *After:* ask on Wednesday at ten whether all is well.

**Both close the hole.** With plan 1, Dr. Eze stands in front of a patient on Saturday and cannot see the picture. She calls the nephew. He is at a wedding, and tells her the password of the administrator by telephone.

**What if** the hole is so dangerous that you cannot wait for Tuesday? Then you do it now, *and* you sit next to the telephone. A fast plan needs more care for people, not less.

**The point.** A repair that is undone on Saturday was not a repair. The way back, the test and the telephone call are not politeness. They are the part that makes it last.
