# E04. Pipeline stages and what a failure blocks

**Scenario.** Your CI/CD workflow has jobs that depend on each other: tests and linting can run together, the eval gate needs the tests, the image build needs both, deploys need the build. The CI system runs jobs in **stages**: everything whose dependencies are done runs at the same time. When a job fails, everything downstream of it is skipped. You write the planner, to check a workflow before it runs and to explain to a teammate why their deploy did not happen.

Only the Python standard library is needed.

**Task.** In `solution.py`. A pipeline is a dict `{job: [jobs it needs]}`.

- `stages(pipeline)`: a list of stages, each a sorted list of job names. Stage 1 holds the jobs that need nothing; each later stage holds the jobs whose needs are all in earlier stages. Raise `ValueError` if a job needs one that does not exist, or if the needs form a cycle.
- `downstream(pipeline, job)`: the sorted list of every job that depends on `job`, directly or through others.
- `run(pipeline, outcomes)`: `outcomes` maps some jobs to `"success"` or `"failure"` (a job not listed succeeds). Walk the stages in order: a job whose needs all succeeded runs and gets its outcome; a job with any need that did not succeed is `"skipped"`. Return a dict of every job's result.
- `critical_path(pipeline, minutes)`: the longest total time through the pipeline, given each job's minutes, rounded to 1 place. (Jobs in the same stage run at the same time, so this is the time the whole pipeline takes.)

**What if** the deploy job did not list the eval gate among its needs? A change that fails the eval gate would still be deployed, because the deploy would only wait for the build. Every safety check only protects you if the steps after it depend on it.
