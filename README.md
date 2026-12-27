# Learn AI Engineering

A personal learning platform that turns the AI Engineering roadmap and curriculum into a daily workflow:
read in-depth lessons, watch the linked videos, do exercises in an in-browser playground, build a real project,
and get it audited by AI. **You cannot start the next module until your project scores at least 80/100.**

> Status: v0 (Phase 0 content). Single user first; multi-user later.

It holds more than one course. `content/courses.json` lists them, and the switcher in the header moves between them.
Each course has its own locks, XP and dashboard; study minutes and the streak are shared.

| Course | State |
|---|---|
| AI Engineering | see `content/ai-engineering/curriculum.json` |
| AI Cybersecurity (12 modules, from no coding at all) | modules 1 to 7 written, 8 to 12 planned: `content/ai-cybersecurity/curriculum.json` |
| Blockchain Engineering (18 modules, for people who can write small programs) | modules 1 and 2 written, 3 to 18 planned: `content/blockchain/curriculum.json` |

## What is in the box

| Part | Where | Notes |
|---|---|---|
| Curriculum maps | `content/<course>/curriculum.json` | Modules that are not written yet show as "content coming" |
| Lessons, examples, exercises, project briefs | `content/<course>/phase-*/` | Written in plain Markdown/YAML, see `docs/CONTENT_GUIDE.md` |
| API (FastAPI + SQLAlchemy) | `backend/` | Progress, gate, study log, GitHub sync, AI audit |
| Web app (React + TypeScript + Tailwind) | `frontend/` | Dashboard, curriculum, lessons, playground, project submit |
| Postgres schema | `supabase/migrations/` | Apply every file, in order |
| Checks | `scripts/` | Content validator, exercise verifier, DDL generator |

## Run it

```bash
# 1. backend
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env            # fill in keys (see below), then export them or use your process manager
cd backend && uvicorn app.main:app_factory --factory --reload   # http://localhost:8000

# 2. frontend (new terminal)
cd frontend && npm install && npm run dev                          # http://localhost:5173
```

Settings (environment variables, see `.env.example`):

- `OPENAI_API_KEY`: required for the AI audit. Without it, submitting a project returns a clear 503.
- `GITHUB_TOKEN` and `SOLUTIONS_REPO` (`owner/repo`): required to push exercise solutions to your solutions repo, and to audit private repos. Use a fine-grained token limited to that repo.
- `GITHUB_APP_CLIENT_ID`, `GITHUB_APP_CLIENT_SECRET`, `GITHUB_APP_PRIVATE_KEY`: let every learner save to their own GitHub account. See `docs/GITHUB_APP.md`.
- **Sign-in (hosted):** `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY` (public by design) and `OWNER_EMAILS` (comma-separated). Owners invite others on the Settings page. In Supabase, keep **Confirm email** on: access is granted by email address, so an unconfirmed address must never get a session.
- `MEMBER_AUDITS_PER_DAY`: AI audits each invited person may run per day (default 5). Owners are not limited.
- `PLATFORM_API_TOKEN`: a shared token, used only when Supabase sign-in is not configured. A hosted server with neither refuses every request. Locally, with neither set, there is no sign-in.
- **Database changes:** Postgres tables come only from `supabase/migrations`. Add a new numbered file and apply it before deploying; `scripts/check_migrations.py` verifies the result against the models.
- `DATABASE_URL`: defaults to local SQLite. For Postgres/Supabase, run every file in `supabase/migrations/` in order and use the Postgres URL.

## How the learning loop works

1. **Concepts**: read each lesson (concept, deep dive, technical example, real-life scenario with "what if" consequences).
2. **Videos and links**: embedded or linked per module.
3. **Exercises**: edit code in the browser, press *Run tests*. Tests execute in your browser (Pyodide), not on the server.
   After 2 failed tries you can reveal the reference solution. Passing exercises can be pushed to your solutions repo.
4. **Project**: build it in your own IDE, push to GitHub, paste the repo URL and press *Submit project*.
5. **Audit**: the server reads the repo, Claude scores each rubric criterion, the server recomputes the total
   (clamped to rubric maximums) and reports what was expected, covered and missing.
6. **Gate**: score >= 80 unlocks the next module. Otherwise fix and resubmit; all attempts are kept.

## Known limits (read this)

- Exercise results are **self-reported by the browser**. They are practice, not proof; the audited project is the gate.
- The browser playground covers pure-Python / NumPy / pandas work. PyTorch and GPU phases will use local or Colab work pushed to GitHub and graded by the audit.
- The audit reads at most 60 files / 150k characters. Large repos are truncated and the report says so.
- The practice terminal is a simulation in the page, not a real Linux. It covers the commands the lessons use and says so when something is missing (loops, `awk`, network commands). Projects are done on real Linux.
- AI scoring is a rubric-guided judgement, not a test run. It cannot execute your code.
- The Pyodide playground and the live GitHub / Anthropic calls are not covered by automated tests in CI (they need a browser and real keys). Backend logic is tested with fakes.

## Tests

```bash
python scripts/validate_content.py     # content structure
python scripts/verify_exercises.py     # every reference passes, every starter fails
python scripts/verify_shell.py         # terminal exercises and lesson commands, in real bash and in the browser terminal (Node 22.18+)
python scripts/verify_clinic_project.py  # the clinic project's self-check catches known mistakes
python scripts/verify_logreader_project.py  # the same for the log reader project
cd backend && python -m pytest -q      # API, gate, audit scoring
cd frontend && npm run build           # type-check and bundle
```
