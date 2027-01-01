# E07. A pipeline that cannot skip a step

**Scenario.** A fintech team in Lagos deploys its pricing service from CI. Last month somebody added a `deploy` job that did not wait for the tests, and a broken build reached production in four minutes. The lead asks for a check that reads the workflow (already loaded from YAML into a Python dict) and refuses it when the order of jobs is unsafe.

The workflow looks like this:

```python
# not runnable: fragment
workflow = {
    "on": ["push", "pull_request"],
    "jobs": {
        "build": {"steps": [{"run": "pip install -r requirements.txt"}]},
        "test": {"needs": ["build"], "steps": [{"run": "pytest -q"}]},
        "scan": {"needs": ["build"], "steps": [{"run": "python scripts/scan_secrets.py ."}]},
        "deploy": {"needs": ["test", "scan"], "if": "github.ref == 'refs/heads/main'",
                    "env": {"API_TOKEN": "${{ secrets.API_TOKEN }}"}, "steps": [{"run": "./deploy.sh"}]},
    },
}
```

**Task.** In `solution.py` write two functions.

1. `job_order(workflow) -> list[str]` returns the job names in an order in which every job comes after all the jobs it `needs`. When several jobs are ready at the same time, take them in alphabetical order. If a job needs a job that does not exist, or the needs form a cycle, raise `ValueError`.
2. `check_workflow(workflow) -> list[str]` returns a sorted list of problems, or `[]` when the workflow is safe. Use exactly these messages:
   - `missing trigger: push` and `missing trigger: pull_request` when `on` lacks one of them.
   - `no job runs the tests` when no step's `run` contains `pytest`.
   - `no job scans for secrets` when no step's `run` contains `scan_secrets`.
   - `unknown job: X needs Y` for every need that names no job, and `jobs form a cycle` when they do. After either of these, skip the checks that follow the needs.
   - `deploy job X does not wait for the tests` and `deploy job X does not wait for the secret scan` when a job whose name starts with `deploy` does not depend, directly or through other jobs, on a job that runs the tests or the scan.
   - `deploy job X can run on any branch` when its `if` does not contain `refs/heads/main`.
   - `job X has a plain secret: NAME` for every `env` entry whose name contains `KEY`, `SECRET`, `TOKEN` or `PASSWORD` (any case) and whose value does not start with `${{ secrets.`. Never put the value itself in the message.

**Why this is a piece of the project.** Your project's CI runs the tests and the secret scan of exercise 3. Run this check over your own workflow dict (load it with `yaml.safe_load`) before you push, and you know the order is right.

**What if** the deploy job needs only `build`? Build and test start together, the deploy finishes first, and the tests go red after the customers already have the new version. Depending "through other jobs" is what makes the order real.

**What if** the message printed the secret it found? Then the CI log, which many people can read, would hold the secret. The name is enough to find and fix it.

*Adapted from the 01 Edu subject [Code-Keeper, the pipelines part](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/14-Cloud-DevOps/code-keeper), rewritten for this course.*
