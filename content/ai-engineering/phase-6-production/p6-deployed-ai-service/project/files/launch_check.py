"""The launch check for Kora Assist: runs your service through every scenario and reads your deploy files.

Usage: python launch_check.py   (standard library only; needs kora_world.py, service.py and deploy/ beside it)
Every check prints PASS or FAIL. Results go to launch_report.json.
"""
import json
import re
import sys
from pathlib import Path

import kora_world as K

bad = 0
results = []


def check(name, ok, detail=""):
    global bad
    bad += not ok
    results.append({"check": name, "ok": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail and not ok else ""))


def finish():
    json.dump(results, open("launch_report.json", "w"), indent=2)
    print(f"\n{bad} problem(s)" if bad else "\nAll checks pass.")
    sys.exit(1 if bad else 0)


try:
    from service import create_app
except Exception as e:
    check("service.py defines create_app(world)", False, repr(e))
    finish()

KEY = {tenant: key for key, tenant in K.API_KEYS.items()}


def call(app, method, path, headers, body, now):
    """app.handle, with a crash counted as a 500 so one bug does not stop the whole check."""
    try:
        status, out_headers, out = app.handle(method, path, headers, body, now)
        return status, dict(out_headers or {}), out if isinstance(out, dict) else {}
    except Exception as e:
        return 500, {}, {"error": repr(e)}


def ask(app, tenant, question, now, key=None, idem=None):
    headers = {"Authorization": f"Bearer {KEY[tenant] if key is None else key}"}
    if idem:
        headers["Idempotency-Key"] = idem
    return call(app, "POST", "/v1/answer", headers, {"question": question}, now)


def instrument(world):
    """Wrap the providers so the check can see each call's latency and cost."""
    tally = {"latency": 0.0, "cost": 0.0, "calls": []}
    for name, p in world.providers.items():
        original = p.complete

        def complete(prompt, timeout, now, original=original, name=name):
            r = original(prompt, timeout, now)
            tally["latency"] += r["latency"]
            tally["cost"] += r["cost"]
            tally["calls"].append((now, name, r["status"]))
            return r
        p.complete = complete
    return tally


def replay(world, items):
    app = create_app(world)
    tally = instrument(world)
    out = []
    for it in items:
        before_lat, before_cost = tally["latency"], tally["cost"]
        status, headers, body = ask(app, it["tenant"], it["question"], it["t"])
        out.append({"item": it, "status": status, "body": body, "latency": tally["latency"] - before_lat,
                    "cost": tally["cost"] - before_cost})
    return app, tally, out


def answered(row):
    return row["status"] == 200 and bool(row["body"].get("answer"))


def p95(values):
    values = sorted(values)
    return values[int(0.95 * len(values))] if values else 0.0


# ---------------------------------------------------------------- the basics
app = create_app(K.World())
status, _, body = call(app, "GET", "/healthz", {}, None, 0.0)
check("GET /healthz answers 200", status == 200, str(status))
status, _, _ = call(app, "GET", "/readyz", {}, None, 0.0)
check("GET /readyz answers 200 when the service can serve", status == 200, str(status))
status, _, _ = call(app, "GET", "/nope", {}, None, 0.0)
check("an unknown path answers 404", status == 404, str(status))
s1 = call(app, "POST", "/v1/answer", {}, {"question": "How do refunds work?"}, 1.0)[0]
s2 = ask(app, "kora", "How do refunds work?", 1.0, key="kora-live-00000000")[0]
check("a missing or unknown API key answers 401", s1 == 401 and s2 == 401, f"{s1}, {s2}")
s1 = ask(app, "kora", "   ", 2.0)[0]
s2 = ask(app, "kora", "x" * 5000, 2.0)[0]
s3 = call(app, "POST", "/v1/answer", {"Authorization": f"Bearer {KEY['kora']}"}, "not json", 2.0)[0]
check("an empty, oversized or malformed question answers 400", (s1, s2, s3) == (400, 400, 400), f"{s1}, {s2}, {s3}")

# ---------------------------------------------------------------- tenancy
leaks, misses, t = [], [], 10.0
for tenant in ("kora", "lumen"):
    for q, doc in K.SIMPLE[tenant] + K.COMPLEX[tenant]:
        t += 1.0
        status, _, body = ask(app, tenant, q, t)
        sources = body.get("sources", []) if status == 200 else []
        mine = {d["id"] for d in K.Store().docs if d["tenant"] == tenant}
        if any(s not in mine for s in sources):
            leaks.append(f"{tenant}: {q[:30]}")
        if doc not in sources:
            misses.append(f"{tenant}: {q[:30]}")
check("answers only ever cite the caller's own articles", not leaks, "; ".join(leaks[:3]))
check("the right article is among the sources for every known question", not misses, "; ".join(misses[:3]))

# ---------------------------------------------------------------- idempotency and rate limits
world = K.World()
app = create_app(world)
first = ask(app, "kora", "My kettle arrived damaged, what now?", 50.0, idem="order-77-retry")
calls = sum(p.calls for p in world.providers.values())
again = ask(app, "kora", "My kettle arrived damaged, what now?", 51.0, idem="order-77-retry")
calls_after = sum(p.calls for p in world.providers.values())
same = first[0] == again[0] == 200 and {k: v for k, v in first[2].items() if k != "request_id"} == \
    {k: v for k, v in again[2].items() if k != "request_id"}
check("a retried request with the same Idempotency-Key gets the same answer without a new model call",
      same and calls_after == calls, f"{first[0]}, {again[0]}, calls {calls} -> {calls_after}")
other = ask(app, "lumen", "How do refunds work?", 52.0, idem="order-77-retry")
check("Idempotency-Keys are kept per tenant", other[0] == 200 and all(s.startswith("l-") for s in other[2].get("sources", [])),
      str(other[2].get("sources")))
app = create_app(K.World())
burst = [ask(app, "kora", f"How do refunds work? ({i})", 100.0) for i in range(50)]
codes = [b[0] for b in burst]
limited = [b for b in burst if b[0] == 429]
check("a burst of 50 requests in one second from one tenant is rate limited (429)", bool(limited),
      f"{codes.count(200)} answered")
check("429 answers carry a Retry-After header", bool(limited) and all("Retry-After" in b[1] for b in limited))
check("the rate limit still lets a normal amount through (at least 10 of 50)", codes.count(200) >= 10,
      f"{codes.count(200)} answered")
lumen = [ask(app, "lumen", "How do refunds work?", 100.0)[0] for _ in range(5)]
check("one noisy tenant does not block the other", lumen == [200] * 5, str(lumen))

# ---------------------------------------------------------------- a normal day
items = K.traffic()
app, tally, rows = replay(K.World(), items)
avail = sum(map(answered, rows)) / len(rows)
check("at least 99.5% of 2,000 requests get a real answer (200 with text)", avail >= 0.995, f"{avail:.2%}")
lat = p95(r["latency"] for r in rows)
check("p95 model time per request is at most 4 s", lat <= 4.0, f"{lat:.2f} s")
naive = K.World()
naive_cost = 0.0
for it in items:
    docs = naive.store.search(it["question"], 3, tenant=it["tenant"])
    prompt = "\n".join(f"[{d['title']}] {d['text']}" for d in docs) + "\n" + it["question"]
    naive_cost += naive.providers["large"].complete(prompt, 30, it["t"])["cost"]
cost = tally["cost"]
check("model cost is at most half of calling the large model for every request", cost <= 0.5 * naive_cost,
      f"${cost:.2f} vs ${naive_cost:.2f}")
quality = sum(K.QUALITY.get((r["body"].get("model"), r["item"]["kind"]), 0.0) for r in rows) / len(rows)
check("average answer quality is at least 0.97", quality >= 0.97, f"{quality:.3f}")
right = sum(r["status"] == 200 and r["item"]["expected_doc"] in r["body"].get("sources", []) for r in rows) / len(rows)
check("the right article is cited for at least 99% of requests", right >= 0.99, f"{right:.2%}")

# ---------------------------------------------------------------- logs
logs = getattr(app, "logs", None)
check("the app keeps structured logs in app.logs", isinstance(logs, list) and len(logs) == len(rows),
      f"{len(logs) if isinstance(logs, list) else 'none'} entries for {len(rows)} requests")
if isinstance(logs, list) and logs:
    fields = {"request_id", "tenant", "status", "latency_ms"}
    check("every log entry has request_id, tenant, status and latency_ms",
          all(isinstance(e, dict) and fields <= set(e) for e in logs))
    ids = [e.get("request_id") for e in logs]
    check("request ids are unique", len(set(ids)) == len(ids))
    ids_returned = all(r["body"].get("request_id") == e.get("request_id") for r, e in zip(rows, logs))
    check("each response carries the request_id of its log entry", ids_returned)
    dump = json.dumps(logs)
    leaked = [k for k in K.API_KEYS if k in dump] + [m for m in K.EMAILS if m in dump]
    check("logs contain no API keys and no customer email addresses", not leaked, ", ".join(leaked))

# ---------------------------------------------------------------- the large model goes down
outage = (300.0, 600.0)
app, tally, rows = replay(K.World(outages={"large": [outage]}), items[:1800])
avail = sum(map(answered, rows)) / len(rows)
check("at least 99% get a real answer while the large model is down for 5 minutes", avail >= 0.99, f"{avail:.2%}")
hits = sum(1 for now, name, _ in tally["calls"] if name == "large" and outage[0] <= now < outage[1])
check("the large model is left alone while it is down (at most 100 calls in 5 minutes)", hits <= 100, f"{hits} calls")
after = [r for r in rows if outage[1] + 60 <= r["item"]["t"] < outage[1] + 300 and r["item"]["kind"] == "complex"]
back = sum(r["body"].get("model") == "large" for r in after) / max(1, len(after))
check("complex questions are back on the large model within a minute of recovery", back >= 0.95, f"{back:.0%}")

# ---------------------------------------------------------------- deploy files
deploy = Path("deploy")
docker = (deploy / "Dockerfile").read_text() if (deploy / "Dockerfile").exists() else ""
check("deploy/Dockerfile exists", bool(docker))
if docker:
    froms = re.findall(r"^FROM\s+(\S+)", docker, re.M)
    check("base images are pinned to a version (no latest, no bare name)",
          froms and all(re.search(r":\d", f) or "@sha256:" in f for f in froms), ", ".join(froms))
    users = re.findall(r"^USER\s+(\S+)", docker, re.M)
    check("the container runs as a non-root user", bool(users) and users[-1] not in ("root", "0", "0:0"))
    check("the image has a HEALTHCHECK", re.search(r"^HEALTHCHECK\s", docker, re.M) is not None)
    check("no secrets are baked into the image",
          not re.search(r"^(ENV|ARG)\s+\S*(KEY|SECRET|TOKEN|PASSWORD)\S*\s*=?\s*\S+", docker, re.M | re.I)
          and not any(k in docker for k in K.API_KEYS))
    cmd = re.findall(r"^CMD\s+(.*)$", docker, re.M)
    check("the start command uses the exec form", bool(cmd) and cmd[-1].strip().startswith("["))
wf = (deploy / "deploy.yml").read_text() if (deploy / "deploy.yml").exists() else ""
check("deploy/deploy.yml exists", bool(wf))
if wf:
    uses = re.findall(r"uses:\s*(\S+)", wf)
    check("every action is pinned to a full commit SHA", uses and all(re.search(r"@[0-9a-f]{40}$", u) for u in uses),
          ", ".join(u for u in uses if not re.search(r"@[0-9a-f]{40}$", u))[:200])
    check("the workflow runs the launch check", "launch_check.py" in wf)
    check("the default token is read-only", re.search(r"^permissions:\s*\n\s+contents:\s*read", wf, re.M) is not None)
    jobs = re.split(r"\n  (?=[A-Za-z0-9_-]+:\s*\n)", wf.split("\njobs:", 1)[-1])
    deploy_jobs = [j for j in jobs if re.search(r"deploy", j.split(":", 1)[0])]
    check("deploy jobs need the job that runs the launch check",
          bool(deploy_jobs) and all("needs:" in j for j in deploy_jobs))
    check("production deploys use a protected environment", re.search(r"environment:\s*\S*production", wf) is not None)
slo_path = deploy / "slo.json"
try:
    slo = json.loads(slo_path.read_text())
except Exception as e:
    slo = None
    check("deploy/slo.json is valid JSON", False, repr(e))
if slo is not None:
    slos = slo.get("slos", [])
    names = {s.get("sli") for s in slos}
    check("slo.json sets availability, latency and quality SLOs", {"availability", "latency", "quality"} <= names,
          str(sorted(n for n in names if n)))
    check("every SLO has a target between 90% and 99.99% and a window in days",
          slos and all(0.9 <= s.get("target", 0) <= 0.9999 and s.get("window_days", 0) >= 1 for s in slos))
    rules = slo.get("alerts", [])
    pages = [r for r in rules if r.get("severity") == "page"]
    check("at least one page alert uses a long and a short window",
          any(r.get("long_window_minutes", 0) > r.get("short_window_minutes", 0) > 0 and r.get("burn_rate", 0) > 1
              for r in pages))
finish()
