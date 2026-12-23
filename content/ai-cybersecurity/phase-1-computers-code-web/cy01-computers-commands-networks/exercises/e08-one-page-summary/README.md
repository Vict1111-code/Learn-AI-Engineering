# E08. One command, one page

**Scenario.** Mrs. Bello has three more branches. She will not read four lists for each one. She wants one short page, produced the same way every time.

**Task.** Write a script that prints exactly this, with the numbers worked out from the files:

```text
SECURITY CHECK
Failed logins: 3
Busiest address: 203.0.113.9
Files others can read: 2
Files others can change: 1
```

- `Failed logins` comes from `auth.log`.
- `Busiest address` is the address with the most failed logins.
- The last two lines count files under `clinic`.

**Hints.**
- You have written every part of this already, in E02 and E04. Now you join them.
- Save a result in a name, then use it: `failed=$(grep -c "Failed password" auth.log)` and later `echo "Failed logins: $failed"`. No spaces around the `=`.
- `uniq -c` puts spaces before the number. Use `tr -s ' '` and then `cut`.

**What if** a branch has no failed logins at all? `Busiest address:` should simply be empty, and the script must not stop. The second test checks this.

**This is a piece of the project.** It is the top of your `check.sh`. You are ready to build the rest.
