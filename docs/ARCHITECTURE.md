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
- **Several courses, one store of progress.** Module ids are unique across courses, so rows need no course column and adding a course needs no migration. The gate, XP and dashboard are computed per course.
- **Practice terminal in the page.** Terminal exercises run in a small shell written in TypeScript (`frontend/src/shell`), so no server runs learner commands. CI compares it with real bash.
- **Gate in the server.** Module N+1 is unlocked only if a passing submission exists for module N. Every module endpoint checks this (HTTP 423), so the UI cannot bypass it.
- **Exercises are practice; projects are the gate.** Exercise results come from the browser and could be faked by the user. Because this is a personal tool that is acceptable. Projects are audited from GitHub content the server reads itself.
- **Audit safety.** Repository files are untrusted input: they are sent inside delimiters with an instruction to ignore embedded instructions; secrets files (`.env`) and binaries are never read; only `github.com` URLs are accepted (no SSRF); the final score is recomputed server-side from per-criterion points clamped to each criterion's maximum; malformed model output returns 502 and is not stored as a score.
- **Solutions repo is separate** from the platform repo so reference material and learner work never mix.
- **Accounts.** The browser signs in with Supabase Auth (email, Google or GitHub; each button appears only when enabled in Supabase) and sends the access token. The API verifies it locally against the project's public keys, then checks the email against `OWNER_EMAILS` and the `members` table on every request, so removing someone is immediate. Every progress row has a `user_id` and every query filters by it.
- **Learners' own GitHub.** A GitHub App with access to the repositories each learner picks. Tokens are made per save, for one repository, and never stored (`docs/GITHUB_APP.md`).
- **What members cannot do.** Write to the owner's repo, have the server's GitHub token used on their repo URLs (it can read the owner's private repos), manage people, or run unlimited audits.
- **Row-level security is on with no policies.** The browser never queries the database; only the API's connection can.
- **Postgres schema comes from `supabase/migrations`.** CI applies every migration to an empty Postgres and fails if the result differs from the SQLAlchemy models (`scripts/check_migrations.py`).

## Data model

`exercise_attempts`, `concept_reads`, `study_logs`, `project_submissions` (see `backend/app/models.py`).
XP = module hours x 10, +25% when the project passed on the first submission. Streak = consecutive days with logged study, ending today or yesterday.
