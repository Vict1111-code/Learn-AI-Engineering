# E05. Lock the patient files without breaking the clinic

**Scenario.** Mrs. Bello read your lists and said: "Fix it. But if the opening hours disappear from the screen in the waiting room, I will hear about it."

That is the real skill. Anyone can lock everything. You must lock the right things.

**Task.** Change permissions so that:

| What | Must become | Why |
| --- | --- | --- |
| the folder `clinic/patients` | `700` | only the owner may enter |
| every file inside `clinic/patients` | `600` | only the owner may read or change |
| `clinic/scripts/nightly-backup.sh` | `700` | the owner must still be able to run it |
| `clinic/public/opening-hours.txt` | stays `644` | the waiting room needs it |

Then prove it: print every file under `clinic` that others can still read, sorted.

**Hints.**
- Lock the files first and the folder last. Then you can never shut yourself out half way.
- A new patient may be added tomorrow. `clinic/patients/*` covers every file, and typing names does not.

**What if** you used `600` on the *folder*? A folder needs `x` to be entered. Nobody could open any patient file, including the nurses' own program. Try it in the terminal: `chmod 600 clinic/patients`, then `cd clinic/patients`.

**This is a piece of the project.** Your `fix.sh` does this, followed by the same search to prove that it worked.
