# E08. The scheduler that runs the weekly job

**Scenario.** Kora's MLOps jobs run from a plain schedule file that the team edits by hand: the drift check every day at 06:00, the retraining job at 02:30, the report at 07:15. The first version of the scheduler checked once a minute and ran a job only when the clock showed **exactly** its time. One morning the server restarted at 02:29 and was back at 02:31: the retraining job never ran, and nobody noticed for a week. Tunde asks for a scheduler that catches up on a job it missed, never runs a job twice in one day, refuses a broken schedule line with a clear log message, and writes every action to a log with the time first. Time is passed in, so the tests never wait.

Only the Python standard library is needed (`datetime`).

**Task.** In `solution.py`. A schedule line looks like `"retrain;02:30;tickets-weekly"`: the job name, the time as `HH:MM`, and the dataset it uses.

- `parse_schedule(line)`: return `{"name": ..., "time": (hour, minute), "dataset": ...}`. Raise `ValueError` if the line does not have exactly three parts separated by `;`, if the name or the dataset is empty (after stripping spaces), or if the time is not two digits, `:`, two digits, with an hour from 0 to 23 and a minute from 0 to 59.
- `stamp(now)`: the time as `"[dd/mm/yyyy hh:mm]"`, for example `"[05/01/2027 02:31]"`.
- `load(lines, now)`: parse every line, skipping blank lines and lines starting with `#`. Return `(schedules, log)`: the good schedules in file order, and one log line `stamp(now) + " Error: malformed schedule: " + line` for each line that failed (the line stripped of spaces).
- `due(schedules, now, done)`: the names of the jobs that should run now, in order of their time and then name. A job is due if its time today is at or before `now`, and `(name, date)` is not in the set `done`, where `date` is `now.date().isoformat()`.
- `tick(schedules, now, done, run)`: for each due job, call `run(name, dataset)`. If it returns without raising, add `(name, date)` to `done` and log `stamp(now) + " " + name + " finished"`. If it raises, log `stamp(now) + " Error: " + name + " failed: " + str(error)` and do **not** mark it done, so the next tick tries again. Return the list of log lines of this tick. One failing job must not stop the others.

**Why this is a piece of the project.** The project's pipeline must be rerunnable: running the same week twice gives the same result. This scheduler is what calls it every week in real life, and the `done` set is why a restart does not train the same model twice.

**What if** the scheduler kept `done` only in memory? After a restart it would forget what ran this morning and run everything again. Store it with the job's results (a table or a file), so "did it run today?" survives a restart.

**What if** the retraining job fails every time, at every tick? It would be retried every minute all day, and the log would fill with the same error. In real schedulers, a failed job waits longer between tries and alerts a person after a few failures. Exercise 4's cooldown is the same idea for the decision to retrain.

*Adapted from the 01 Edu subject [piscine-devops raid, Backup manager](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/00-Piscines/piscine-devops/raids/backup_manager), rewritten for this course.*
