# E04. Find what everyone can read

**Scenario.** Patients' details are leaking from Hope Clinic. There has been no break-in. You suspect something simpler: any account on the shared computer can open the patient files.

The clinic's files are in the folder `clinic`.

**Task.** Create two lists in the folder `report` (it already exists):

1. `report/readable.txt`: every **file** under `clinic` that **others can read**, sorted.
2. `report/writable.txt`: every **file** under `clinic` that **others can change**, sorted.

**Hints.**
- `find clinic -type f -perm /004` finds files where others have `r`.
- Others' `w` has the value 2. What number does that give?
- `>` sends the result to a file. Sort before you save.

**What if** you searched only for `777`? You would miss a file set to `646` or `666`. They are just as open. Ask about the *right* you care about, not about one exact number.

**What if** a script that root runs every night is in the second list? Anyone with an account can add a line to it, and tonight root will run it for them.

**This is a piece of the project.** These two lists are the most important part of your report to the clinic.
