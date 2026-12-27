"""Kora Assist, ready to launch: one reference answer for Project 6.

create_app(world) returns an App whose handle(method, path, headers, body, now) returns (status, headers, body).
"""
import re

from kora_world import is_simple

DEADLINE = 8.0
MAX_QUESTION = 2000
RATE, BURST = 5.0, 20.0                    # per tenant: tokens per second, bucket size
CACHE_TTL = 3600.0
IDEMPOTENCY_TTL = 24 * 3600.0
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")


class Breaker:
    """Opens after 5 failures in the last 10 calls; one probe after a 10-second cool-down."""

    def __init__(self, window=10, failures=5, cool_down=10.0):
        self.window, self.failures, self.cool_down = window, failures, cool_down
        self.state, self.results, self.opened_at, self.probing = "closed", [], 0.0, False

    def allow(self, now):
        if self.state == "open" and now - self.opened_at >= self.cool_down:
            self.state, self.probing = "half_open", False
        if self.state == "closed":
            return True
        if self.state == "half_open" and not self.probing:
            self.probing = True
            return True
        return False

    def record(self, ok, now):
        if self.state == "half_open":
            self.state = "closed" if ok else "open"
            self.opened_at, self.results, self.probing = (self.opened_at if ok else now), [], False
            return
        self.results = (self.results + [ok])[-self.window:]
        if self.results.count(False) >= self.failures:
            self.state, self.opened_at, self.results = "open", now, []


class App:
    def __init__(self, world):
        self.world = world
        self.logs = []
        self.breakers = {name: Breaker() for name in world.providers}
        self.buckets = {}                  # tenant -> [tokens, last time]
        self.cache = {}                    # (tenant, normalised question) -> (expires, body)
        self.idempotent = {}               # (tenant, key) -> (expires, status, body)

    # ---------------------------------------------------------------- plumbing
    def handle(self, method, path, headers, body, now):
        request_id = f"req-{len(self.logs) + 1:07d}"
        tenant, cached = None, False
        try:
            if method == "GET" and path == "/healthz":
                status, out = 200, {"ok": True}
            elif method == "GET" and path == "/readyz":
                ready = any(b.state != "open" for b in self.breakers.values())
                status, out = (200, {"ready": True}) if ready else (503, {"ready": False})
            elif method == "POST" and path == "/v1/answer":
                tenant = self._tenant(headers)
                if tenant is None:
                    status, out = 401, {"error": "missing or unknown API key"}
                else:
                    status, out, cached = self._answer(tenant, headers, body or {}, now)
            else:
                status, out = 404, {"error": "not found"}
        except Exception:                  # never leak a stack trace to the caller
            status, out = 500, {"error": "internal error"}
        out = dict(out, request_id=request_id)
        extra = {"Retry-After": "1"} if status == 429 else {}
        self.logs.append({"request_id": request_id, "time": now, "method": method, "path": path, "tenant": tenant,
                          "status": status, "model": out.get("model"), "cached": cached,
                          "latency_ms": round(out.get("_latency", 0.0) * 1000), "cost": out.get("_cost", 0.0)})
        return status, dict({"Content-Type": "application/json"}, **extra), \
            {k: v for k, v in out.items() if not k.startswith("_")}

    def _tenant(self, headers):
        auth = {k.lower(): v for k, v in headers.items()}.get("authorization", "")
        return self.world.api_keys.get(auth[7:]) if auth.startswith("Bearer ") else None

    def _allow(self, tenant, now):
        tokens, last = self.buckets.get(tenant, [BURST, now])
        tokens = min(BURST, tokens + (now - last) * RATE)
        ok = tokens >= 1
        self.buckets[tenant] = [tokens - 1 if ok else tokens, now]
        return ok

    # ---------------------------------------------------------------- the endpoint
    def _answer(self, tenant, headers, body, now):
        question = body.get("question") if isinstance(body, dict) else None
        if not isinstance(question, str) or not question.strip():
            return 400, {"error": "question is required"}, False
        if len(question) > MAX_QUESTION:
            return 400, {"error": f"question is longer than {MAX_QUESTION} characters"}, False
        key = {k.lower(): v for k, v in headers.items()}.get("idempotency-key")
        if key and (tenant, key) in self.idempotent and self.idempotent[(tenant, key)][0] > now:
            _, status, out = self.idempotent[(tenant, key)]
            return status, out, True
        if not self._allow(tenant, now):
            return 429, {"error": "too many requests, retry shortly"}, False
        status, out, cached = self._fresh_or_cached(tenant, question, now)
        if key and status == 200:
            self.idempotent[(tenant, key)] = (now + IDEMPOTENCY_TTL, status, out)
        return status, out, cached

    def _fresh_or_cached(self, tenant, question, now):
        clean = " ".join(EMAIL.sub("[email]", question).lower().split())
        hit = self.cache.get((tenant, clean))
        if hit and hit[0] > now:
            return 200, dict(hit[1], _latency=0.01, _cost=0.0), True
        docs = self.world.store.search(clean, k=3, tenant=tenant)
        prompt = "Answer from these articles only.\n" + "\n".join(f"[{d['title']}] {d['text']}" for d in docs) + \
            f"\nQuestion: {clean}"
        order = ["small", "large"] if is_simple(question) else ["large", "small"]
        spent, cost = 0.0, 0.0
        for name in order:
            breaker = self.breakers[name]
            if not breaker.allow(now + spent):
                continue
            r = self.world.providers[name].complete(prompt, min(4.0, DEADLINE - spent - 0.2), now + spent)
            spent, cost = spent + r["latency"], cost + r["cost"]
            breaker.record(r["ok"], now + spent)
            if r["ok"]:
                out = {"answer": r["text"], "sources": [d["id"] for d in docs], "model": name}
                if name == order[0]:       # keep only best answers; a fallback's answer must not outlive the outage
                    self.cache[(tenant, clean)] = (now + CACHE_TTL, out)
                return 200, dict(out, _latency=spent, _cost=cost), False
        return 503, {"error": "the assistant is unavailable, please try again shortly", "_latency": spent,
                     "_cost": cost}, False


def create_app(world):
    return App(world)
