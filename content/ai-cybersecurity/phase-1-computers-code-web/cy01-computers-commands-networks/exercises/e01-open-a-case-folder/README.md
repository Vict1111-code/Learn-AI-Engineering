# E01. Open a case folder

**Scenario.** Hope Clinic is a small clinic with one shared Linux computer. Patients' details have been leaking and the manager, Mrs. Bello, has asked you for a first security check. Before anyone investigates anything, they set up a clean place to work. If you mix your notes with the evidence, nobody can trust either.

The clinic gave you a folder called `from-clinic`. It contains `auth.log` and `ports.txt`.

**Task.** Write commands that:

1. Create a folder `case` with three folders inside it: `evidence`, `notes` and `report`.
2. **Copy** both files from `from-clinic` into `case/evidence`. The originals must stay where they are.
3. Create `case/notes/timeline.txt` with exactly this first line: `Case opened: Hope Clinic`
4. Add a second line to the same file: `Evidence copied, originals untouched`

**Try it in the terminal first.** Use `ls -R` to see the whole tree. When it works, put the commands in `solution.sh`.

**What if** you used `mv` instead of `cp`? The clinic would no longer have its own log. If this ever went to court, nobody could compare your copy with the original.

**This is a piece of the project.** The project also starts by setting up the evidence and keeping it apart from your own work.
