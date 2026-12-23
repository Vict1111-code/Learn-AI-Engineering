# Writing content

Add a module by creating `content/<course>/<phase-dir>/<module-dir>/` and setting `"status": "ready"` in `content/<course>/curriculum.json`.

```
module.yaml            id, title, hours (must match curriculum.json), summary, objectives, videos, resources, related_practice, project
concepts/cNN-slug.md   frontmatter (id, title, minutes) + sections below
examples.md            worked examples, each with a real-life scenario and a "what if"
exercises/eNN-slug/    README.md, starter.py, reference.py, test_solution.py
project/               brief.md and rubric.yaml (criteria points sum to 100, pass_mark 80)
```

Every concept needs: `## Concept`, `## Deep dive`, a technical example, `## Real-life scenario` including at least one
"What if ..." consequence, `## Common mistakes`, `## Check yourself`. Aim for 600+ words.

## Rules

- Compose in your own words from reliable sources (official docs, books, well-known courses). Do not paste copyrighted text; quotes stay short and are attributed.
- Only add a `youtube_id` you have verified from the video's own page. Otherwise use `url`.
- Exercises are pieces of the module project, scenario-based, and tested: the reference must pass and the starter must fail (`scripts/verify_exercises.py`).
- Tests that need time or randomness take an injected `sleep`/`clock`/seed.
- Data used in projects is synthetic and labelled as such, unless you have the right to use real data.
- Run `python scripts/validate_content.py` before committing.
- Every ```python block in a lesson must run on its own (`python scripts/check_snippets.py`) and the numbers quoted next to it must be what it prints. A deliberate fragment starts with the line `# not runnable: fragment`.

## Courses
Every course has its own folder: `content/ai-engineering/`, `content/ai-cybersecurity/`, `content/blockchain/`. It holds the course's `curriculum.json` and its phase folders. `content/courses.json` lists the courses and points to each curriculum file. Nothing else belongs directly in `content/`.
Module ids must be unique across all courses (the cybersecurity course uses `cy01` to `cy12`, the blockchain course `bc01` to `bc18`), because progress is stored by module id alone.

## A daily plan (optional)
Add `plan:` to `module.yaml` to give the module a **Daily plan** tab and a "Day N" card on the dashboard. Every lesson and exercise must
appear exactly once, and one day needs `project: true`. A day is done when everything in it is done, so nothing extra is stored.

```yaml
plan:
  - day: 1
    title: Meet the machine
    focus: One or two sentences on how to spend the day.
    concepts: [c01, c02]
    exercises: [e01-open-a-case-folder]
```

## Videos and links inside a lesson
`use_with: [c01]` on a video, resource, GitHub example or `related_practice` shows it inside that lesson as well as under Resources.

## Practice from the learning-platform repo
Before writing a module, look in [learning-platform](https://github.com/Vict1111-code/learning-platform/tree/master/curriculum) for tasks that fit, and add them under `related_practice`.
- Read the task first. In `why`, say what it trains, and what to leave out or do differently (another language, a mistake in the text). In `type`, say how long it takes and what it needs.
- Link to a fixed commit, as the existing links do. Do not copy the text: the licence of the original subjects has not been settled yet.
- Leave out tasks that build malware or avoid detection, and those that collect data about private people.

## A Python scratchpad under each lesson
`scratchpad: python` in `module.yaml` puts an editor under every lesson. It offers the lesson's own ```python blocks and runs them in the page.
For a block that is meant to fail, write `It stops with:` and then the traceback as a ```text block. `scripts/check_snippets.py` checks both kinds.

Flask, Werkzeug and SQLite work in the page, in the scratchpad and in exercises: `frontend/src/pyPackages.ts` loads them only when the code mentions them. Talk to the site with `app.test_client()`, because a page cannot open ports.
Two first lines mark a block that the page cannot run, so it is not offered there: `# ... real terminal ...` (still run by the checker) and `# Needs the internet ...` (not run at all).

## Terminal exercises
A folder with `README.md`, `starter.sh`, `reference.sh` and `checks.yaml` runs in the browser's practice terminal instead of Pyodide.

```yaml
files:                      # present in every case; mode is optional
  - {path: clinic/a.txt, content: "text\n", mode: "644"}
cases:                      # each case starts from fresh files; use at least two so that typed-in answers fail
  - name: Monday
    files: [{path: auth.log, content: "..."}]
    checks:
      - {name: What the learner sees, stdout: "4"}
```

Checks: `stdout`, `stdout_has`, `stdout_lacks`, `exists`, `missing`, `mode` + `path`, `file` + `equals` / `has` / `lacks`, `status`.
In a lesson, a ```bash block followed by the line `It prints:` and a ```text block is run in both shells and compared.
`python scripts/verify_shell.py` checks all of this. When you need a new command, add it to `frontend/src/shell/commands.ts` and add cases to `scripts/shell_cases.txt`.

## An answer key for the auditor
`grader_notes:` in `rubric.yaml` is sent to the AI auditor and never to the learner. Use it for the correct values and for what a strong answer contains.

## Exercises that need PyTorch
The browser playground has no PyTorch. If `test_solution.py` imports `torch` at the top level, the platform marks the
exercise as `local`: the learner downloads `solution.py` and one check file, runs it, and pastes the `RESULT` line back.
The line contains a hash of the solution, the tests and the score, so results cannot be mixed up by accident. It is still
self-reported, like the browser results. `node frontend/tests/local_check.test.mjs` runs every such exercise this way.
Tests must pass on the CPU and should finish in a few seconds.
