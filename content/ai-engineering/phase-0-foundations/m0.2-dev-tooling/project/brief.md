# Project: Reproducible Python Service with CI

## The real problem
Small teams lose days to "it works on my machine", leaked keys and untested changes. You will build the template that prevents those problems: a small service that is tested, containerised and checked on every push. You will reuse this template for every later project.

## What you build
A repository folder `m0.2-reproducible-service/` in **your solutions repo** containing a tiny HTTP-free Python package `pricing` and the tooling around it.

### The package
`pricing/` with two modules:
- `vat.py`: `add_vat(amount: float, rate: float = 0.075) -> float`, rounds to 2 decimals, raises `ValueError` for negative amounts or rates outside 0 to 1.
- `settings.py`: `load_settings(env: Mapping[str, str])` that requires `SERVICE_NAME` and optionally reads `VAT_RATE` (default 0.075), raising a clear error if a required value is missing or `VAT_RATE` is not a valid number.

### The tooling
1. `requirements.txt` with pinned versions, and `requirements-dev.txt` for test tools.
2. `.gitignore` covering `.venv/`, `__pycache__/`, `.env`, `.pytest_cache/`.
3. `.env.example` listing every variable with fake values. No real `.env` committed.
4. `tests/` with at least 10 pytest tests covering normal, edge and failing cases for both modules. Tests must not read real environment variables.
5. `.github/workflows/ci.yml` that installs dependencies and runs the tests on push and pull request.
6. A `Dockerfile` (slim base image, dependencies installed before code, non-root user) and a `.dockerignore`.
7. A `scripts/scan_secrets.py` based on your exercise E03, plus a CI step that runs it over the repo and fails if it finds anything.
8. `README.md`: how to create the environment, run the tests, build and run the container.

### Git history requirements
Work on a branch, use at least 5 commits that follow the Conventional Commits format, and open a pull request into `main` (the PR URL can be in the README).

## Out of scope
No web framework, no database, no deployment.

## Hints
- Reuse your solutions from exercises E01 to E04.
- Run the CI commands locally before pushing.
- If you cannot run Docker on your machine, write the Dockerfile carefully anyway and say in the README that you could not build it. The audit looks at correctness of the file, not at a built image.
