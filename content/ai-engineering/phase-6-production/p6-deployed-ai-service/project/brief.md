# Project 6: Launch Kora Assist

## The real problem

Kora Assist began as a prototype: a function that searches the help articles and asks a model. It works in a demo. Next month two shops, Kora Home and Lumen Lighting, will send their customers to it. Before that, the team holds a **launch review**, and the prototype would fail it on almost every line: any shop can see the other's articles, a retried request is charged twice, one busy shop can starve the other, the big model answers every question at full price, an outage at the model provider takes the whole service down, the logs are empty, and nothing describes how it is built, shipped or watched.

You make it ready to launch. This project puts Phase 6 together: service design (Module 6.1), cost and latency (6.2), serving choices (6.3), CI/CD and containers (6.4), operating models over time (6.5) and reliability (6.6).

## What you get

From the project files:

- `kora_world.py`: the world the service runs in: tenants and API keys, a document store, two model providers (`large` and `small`), and the traffic the launch check replays. Its docstring is the contract; read it first.
- `service.py`: the prototype. `create_app(world)` returns an app with `handle(method, path, headers, body, now)` returning `(status, headers, body)`.
- `launch_check.py`: the launch review as code. It runs your service through every scenario, reads your deploy files, and prints PASS or FAIL for each line.

## What you build

### 1. The service (`service.py`)

Keep the same interface. The launch check requires:

- **Endpoints**: `GET /healthz` and `GET /readyz` answer 200; unknown paths answer 404.
- **Authentication and validation**: a missing or unknown `Authorization: Bearer <key>` answers 401; an empty, oversized (over 2,000 characters) or malformed question answers 400; a bug never crashes a request (500 with no details, at worst).
- **Tenant isolation**: answers cite only the caller's own articles, and the right article.
- **Idempotency**: a retried request with the same `Idempotency-Key` gets the same answer without a new model call; keys are kept per tenant.
- **Fair rate limits**: a burst from one tenant gets 429 with `Retry-After` while a normal amount still gets through, and the other tenant is not affected.
- **Cost and quality**: over 2,000 realistic requests, model cost at most half of "the large model for everything", with average answer quality of at least 0.97 (the small model is as good on short, single questions; see the docstring).
- **Reliability**: at least 99.5% of requests get a real answer on a normal day, and at least 99% while the large model is down for five minutes, without hammering it, and back on it within a minute of recovery. p95 model time per request at most 4 s.
- **Logs**: one structured entry per request in `app.logs`, with `request_id`, `tenant`, `status` and `latency_ms`; each response carries its `request_id`; no API keys or customer email addresses anywhere in the logs.

### 2. The deploy files (`deploy/`)

- `deploy/Dockerfile`: pinned base image, non-root user, `HEALTHCHECK`, no secrets, exec-form start command. Add a small WSGI adapter (`server.py`) if you want to run it for real.
- `deploy/deploy.yml`: a GitHub Actions workflow that runs `launch_check.py`, builds one image, deploys to staging and then to production through a protected `production` environment. Actions pinned to commit SHAs; read-only default token; deploy jobs `needs` the check.
- `deploy/slo.json`: availability, latency and quality SLOs (`{"slos": [{"name", "sli", "description", "target", "window_days"}], "alerts": [{"slo", "severity", "long_window_minutes", "short_window_minutes", "burn_rate"}]}`), with burn-rate alerts.

### 3. The launch review (`LAUNCH.md`, two to three pages)

- **Architecture**: a diagram (boxes and arrows in text are fine) and one line per component.
- **Decisions**: model routing, cache, timeouts, breaker, rate limits, with the numbers from the launch check that justify each.
- **Cost**: cost per 1,000 requests, and what it would be at ten times the traffic.
- **Operating it**: SLOs and alerts, the runbook for "large model down", the rollout plan (canary and rollback), and how the router and prompts will be monitored and updated over time (Module 6.5).
- **Risks**: the three things most likely to go wrong in the first month, and what you have in place for each.

`python launch_check.py` must show no problems.

## Out of scope, and the optional stretch

Real providers, a real database and a real cloud account. If you have a free account on a platform that runs containers, deploy the image, point a real model behind `World`, and add the URL to `LAUNCH.md`. It is not graded.

## Hints

- Fix one group of checks at a time, in the order of the list above, and rerun the check each time.
- Filter by tenant inside the search, not afterwards.
- Cache answers per tenant, and keep a fallback model's answer out of the cache: it should not outlive the outage.
- Put the request id on everything: the response, the log line, and later the trace.
- Phase 6's exercises already wrote most of the parts: the breaker (6.6), the token bucket (6.6), the cascade (6.2), the idempotency store (6.1).
