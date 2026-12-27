# Project: Ship Kora Assist Safely

## The real problem

Kora Assist is deployed by hand: an engineer builds an image on their laptop, pushes it, and restarts the servers. Last month this went wrong twice. A release with a broken prompt reached every customer at once and stayed for an hour before anyone noticed. And an image built on a laptop included a `.env` file with a live API key. The CTO wants releases that are boring: every change tested and evaluated, built the same way every time, deployed to a small share of traffic first, and rolled back automatically when it hurts users.

You build the three pieces: the container image, the CI/CD workflow, and the rules that decide whether a canary release goes ahead.

## What you get

From the project files:

- `app/server.py` and `app/requirements.txt`: a stand-in for the Kora Assist API, enough to build an image.
- `scenarios.py`: eight canary rollouts as they would look on the release dashboard: at each checkpoint, cumulative numbers for the current release (baseline) and the new one (canary): requests, errors, p95 latency, thumbs-down ratings and the automatic grader's score on sampled replies.
- `release_check.py`: checks your three files.

## What you build

### 1. `Dockerfile`

An image for `app/` that:

- starts from a base image pinned to a version (not `latest`);
- installs dependencies before copying the code, so code changes do not reinstall everything;
- runs as a non-root user;
- contains no secrets (no `ENV` or `ARG` with a key, token, secret or password);
- has a `HEALTHCHECK` that calls `/health`;
- starts the server with an exec-form `CMD` (a JSON list).

Add a `.dockerignore` too (not checked, but your rubric grader will look): `.env`, `.git` and test data should never reach the image.

### 2. `deploy.yml` (a GitHub Actions workflow)

Jobs named `test`, `eval-gate`, `build`, `deploy-staging` and `deploy-production`, where:

- it runs on pull requests and on pushes to `main`, but builds and deploys only on pushes;
- each job `needs` the one before it, so a failed eval gate stops the release;
- default permissions are `contents: read`, and jobs ask for more only where they need it;
- every action is pinned to a full 40-character commit SHA;
- cloud access uses OIDC (`id-token: write`) in the deploy jobs only, with no long-lived cloud keys;
- no secret is echoed into a command;
- production deploys through a protected `environment: production` (which can require an approval);
- the test and eval-gate jobs have a `timeout-minutes`.

### 3. `canary.py` with `decide(baseline, canary)`

Return `"rollback"`, `"hold"` or `"promote"` for one checkpoint, by these rules, in this order:

1. **Emergency stop**: with at least 50 canary requests and an error rate above 5%, roll back at once.
2. **Wait for evidence**: with fewer than 500 canary requests, hold.
3. **Errors**: roll back if the canary's error rate is more than 1 percentage point above the baseline's.
4. **Latency**: roll back if the canary's p95 is more than 20% above the baseline's.
5. **Users**: with at least 50 ratings, roll back if the canary's thumbs-down rate is more than 3 percentage points above the baseline's.
6. **Grader**: if both have an eval score, roll back if the canary's is more than 2 points below the baseline's.
7. Otherwise, promote.

`python release_check.py` must show no problems.

### 4. `RELEASE.md` (about one page)

- The path of a change from pull request to all customers, step by step, with what stops it at each step.
- How you would roll back, how long it takes, and what cannot be rolled back by redeploying an image (database changes, an index rebuild, a provider's model update) and how you handle each.
- What you would add next: image signing, a software bill of materials, a feature flag for the prompt version, shadow traffic for a new model.

## Out of scope

Actually running the workflow or a cloud deploy; `deploy.sh`, `smoke_test.sh` and `canary_watch.py` are named in the workflow but not written. Module 6.6 covers what happens when production breaks anyway.

## Hints

- The order of `COPY` and `RUN` lines decides what Docker can cache. Copy `requirements.txt`, install, then copy the code.
- `release_check.py` reads the workflow as text. Keep job names exactly as above and put `needs:` inside each job.
- For the canary, compute rates from the cumulative counts each time; guard against dividing by zero.
- Read each scenario in `scenarios.py` and say in a sentence why it should end the way it does before you write code.
