# Architecture

```
React app (Vite)  --/api-->  FastAPI  --SQLAlchemy-->  SQLite (local) / Postgres (Supabase)
   |                            |
   | Pyodide web worker         +--> GitHub contents API  (push solutions, read project repos)
   | runs exercise tests        +--> Anthropic API        (project audit)
   v
 content/ (Markdown, YAML, .py)  <- read-only, loaded by the API at start-up
```

## Decisions

- **Content as files.** Lessons and exercises are plain files in Git so they can be reviewed, diffed and validated in CI. The database stores only the learner's progress.
- **Gate in the server.** Module N+1 is unlocked only if a passing submission exists for module N. Every module endpoint checks this (HTTP 423), so the UI cannot bypass it.
- **Exercises are practice; projects are the gate.** Exercise results come from the browser and could be faked by the user. Because this is a personal tool that is acceptable. Projects are audited from GitHub content the server reads itself.
- **Audit safety.** Repository files are untrusted input: they are sent inside delimiters with an instruction to ignore embedded instructions; secrets files (`.env`) and binaries are never read; only `github.com` URLs are accepted (no SSRF); the final score is recomputed server-side from per-criterion points clamped to each criterion's maximum; malformed model output returns 502 and is not stored as a score.
- **Solutions repo is separate** from the platform repo so reference material and learner work never mix.
- **Single user, seam for more.** `current_user` is one dependency. To go multi-user: add a `user_id` column to each table, derive it in `current_user` from an OAuth session, filter every query by it, and tighten the row-level security policies in the generated SQL.
- **Postgres schema is generated** from the models (`scripts/gen_postgres_ddl.py`); CI fails if the committed SQL is stale.

## Data model

`exercise_attempts`, `concept_reads`, `study_logs`, `project_submissions` (see `backend/app/models.py`).
XP = module hours x 10, +25% when the project passed on the first submission. Streak = consecutive days with logged study, ending today or yesterday.
