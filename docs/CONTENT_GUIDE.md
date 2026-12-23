# Writing content

Add a module by creating `content/<phase-dir>/<module-dir>/` and setting `"status": "ready"` in `curriculum.json`.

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

## Exercises that need PyTorch
The browser playground has no PyTorch. If `test_solution.py` imports `torch` at the top level, the platform marks the
exercise as `local`: the learner downloads `solution.py` and one check file, runs it, and pastes the `RESULT` line back.
The line contains a hash of the solution, the tests and the score, so results cannot be mixed up by accident. It is still
self-reported, like the browser results. `node frontend/tests/local_check.test.mjs` runs every such exercise this way.
Tests must pass on the CPU and should finish in a few seconds.
