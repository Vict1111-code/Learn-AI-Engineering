# Project: A first security check for Hope Clinic

## The real problem

Small clinics, schools and shops keep private information on one shared computer. Nobody checks it, because a security company costs more than the computer did. Then patients hear their own diagnosis in the market, or one morning nothing opens.

A person who can collect the facts, fix the simple things and explain them in plain words can prevent most of that. After this project, that person is you. What you build here works on a real computer, and you can offer the same check to a small business near you **once the owner has agreed in writing**.

## The situation

**Mrs. Bello**, the manager of Hope Clinic, wrote to you:

> Patients say people outside know about their illnesses. The computer has been slow since last week. And the staff tell me the appointment website is not safe, but nobody can say why. I am not a computer person. Please tell me what is wrong, what you fixed, and what I must do. We also have a branch in the north, so I want a check that we can run again there.

You receive an evidence pack from the clinic's Linux computer. **Everything in it is made up**, so you can share your work freely. The dates in it are January 2027, and the evidence was collected on 13 January.

| File | What it is |
| --- | --- |
| `auth.log` | who tried to log in, and whether it worked |
| `clinic/` | a copy of the clinic's folder, with its permissions |
| `processes.txt` | the programs that were running |
| `ports.txt`, `expected.txt` | the open ports, and those that should be open |
| `pageload.txt` | one visit to the appointment website, recorded with `curl -v` |

## Where to build it

You need a real Linux terminal. Pick one:

- **GitHub Codespaces** (easiest, works in the browser, nothing to install): create your repo on GitHub, then **Code → Codespaces → Create codespace**. Free personal accounts include 120 core hours a month, which is 60 hours on the smallest machine (2 cores). Stop the codespace when you finish for the day.
- **WSL on Windows**: run `wsl --install` in PowerShell as administrator, restart, and open *Ubuntu*. Work inside your Linux home folder (`cd ~`), not in `/mnt/c`, because Windows folders ignore Linux permissions.
- **A virtual machine** with Ubuntu.

Create a folder `cy01-clinic-security-check` in your solutions repo. Download the two project files below into it, then:

```bash
bash make_evidence.sh main
bash make_evidence.sh north
```

## What you build

```text
cy01-clinic-security-check/
  make_evidence.sh   (given)
  self_check.sh      (given)
  check.sh           part 1
  fix.sh             part 2
  report.md          part 3
  page-load.md       part 4
  network-map.md     part 5
  README.md
  self_check.txt     the output of self_check.sh
  .gitignore         one line: evidence-*/
```

### Part 1. `check.sh`: collect the facts

`bash check.sh evidence-main` must print these lines, with these exact labels and the right values. Exercises E02 to E08 gave you every piece.

```text
SECURITY CHECK: evidence-main
Failed logins:
Busiest address:
Logins by the busiest address:
Files others can read:
Files others can change:
Unexpected open ports:
Programs started from /tmp:
Page address:
Page encryption:
Page status:
Page cookies:
```

- **Logins by the busiest address** is the one new piece. It counts how many times the busiest attacker *succeeded*. Think about why this may be the most important number on the page.
- **Unexpected open ports** goes on one line, smallest first, separated by spaces. `tr '\n' ' '` turns lines into one line.
- The same script must work on `evidence-north` with nothing changed. Mrs. Bello will run it there.

Two notes about real bash. `$1` is the first word after the script's name, so `cd "$1"` enters the evidence folder. And `grep -c` prints `0` correctly when nothing matches, but it also reports "failure", which stops a script that uses `set -e`. If you use `set -e`, write `grep -c ... || true`.

### Part 2. `fix.sh`: fix what can be fixed safely

`bash fix.sh evidence-main` must:

- make every patient file and the salary file `600`, and the `patients` folder and the backup script `700`;
- leave the public files readable by everyone, but changeable only by their owner (`644`);
- change **permissions only**, never the contents of a file;
- finish by printing what others can still read and still change, so that anyone can see it worked.

### Part 3. `report.md`: tell a manager the truth

At most two pages, written **to Mrs. Bello**. No unexplained technical words. Include:

1. **The short answer**, in at most five sentences. If she reads nothing else, what must she know?
2. **What I found.** One table: finding, the evidence (file and exact line or number), what could happen, and how urgent it is (today, this week, later). Order it by urgency.
3. **The story of the night.** Several of these facts belong together. Put them in order of time and say what you believe happened. Separate clearly what the evidence *proves* from what you only *suspect*.
4. **What I fixed**, with before and after.
5. **What you must do**, as a list of steps with a person and a time for each.
6. **What I could not check**, and what would be needed.

Do not blame a member of staff unless the evidence is about that person. A name in a list of failed logins is not a crime.

### Part 4. `page-load.md`: explain one visit to a website

One page, for someone who has never studied computers. Use the recording in `pageload.txt` and go through the four steps: DNS, TCP, TLS, HTTP. For each step: what is asked, what was answered in *this* recording, and what the user would see if this step failed. Then answer Mrs. Bello's question: is the website safe? Look closely at the certificate's date and at the two cookie lines.

### Part 5. `network-map.md`: map a network you are allowed to look at

Draw the network of your own home, or of a place where the owner has said yes. Text boxes and arrows are fine. Show the internet, the router and each device, with its kind and its private address. Mark one weak point and what you would change. If you use a codespace, `ip addr` shows the codespace's own network, so collect addresses from your router's page or your phone's Wi-Fi settings.

**Privacy:** never publish your public IP address, your Wi-Fi name or password, or the names of people. Write "router", "phone 1", "laptop". State in one line whose network it is and that you had permission.

## Before you submit

```bash
bash self_check.sh | tee self_check.txt
```

It says what is wrong without giving the answer. Commit `self_check.txt`, push, and give the platform a link to the folder. The auditor reads your scripts and your writing. A perfect self-check with an empty report does not pass.

## A plan for the work

| Hours | Do |
| --- | --- |
| 1 | Set up Linux and the repo, make the evidence, read every file with your own eyes |
| 3 | `check.sh`, one line at a time, testing on both branches |
| 1.5 | `fix.sh` |
| 3 | `report.md`. Write it, sleep, then cut a quarter of it |
| 1 | `page-load.md` |
| 1 | `network-map.md` |
| 0.5 | README, self-check, read everything once more, submit |

## Out of scope

No Python, no scanning tools, no attacks. Do not connect to any address in the evidence.
