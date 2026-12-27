"""Kora Assist's traffic for one week, and a simulator that prices and times it under a configuration.

Everything is deterministic and made up, but shaped like real traffic. Prices are illustrative, in the style of
real price lists (US dollars per million tokens); check your provider's page for real ones.
Standard library only.
"""
import hashlib
import json
import random

MODELS = {
    # price per 1M tokens: input, cached input, output; latency: seconds to first token, seconds per input token, tokens per second
    "large": {"input": 3.00, "cached_input": 0.30, "output": 15.00, "ttft": 0.55, "prefill": 0.00012, "tps": 60},
    "small": {"input": 0.25, "cached_input": 0.025, "output": 1.25, "ttft": 0.25, "prefill": 0.00004, "tps": 180},
}
BATCH_DISCOUNT = 0.5          # batch jobs cost half, and may take up to 24 hours
SYSTEM_TOKENS = 900           # the system prompt and tool definitions, identical on every request
TURN_TOKENS = 120             # one earlier message in the conversation
CHUNK_TOKENS = 350            # one retrieved document chunk
QUESTION_TOKENS = 40
CACHE_HIT_SECONDS = 0.05
ROUTES = ["faq", "order_status", "refund", "complaint"]
SMALL_SKILL = {"faq": 0.97, "order_status": 0.96, "refund": 0.62, "complaint": 0.45}   # small model is right if difficulty < this
LARGE_SKILL = 0.975
BASELINE = {
    "routes": {r: {"model": "large", "top_k": 5, "history_turns": 10, "max_output_tokens": 4000} for r in ROUTES},
    "prompt_caching": False, "response_cache": False, "nightly_batch": False,
}


def _u(*parts):
    """A deterministic number in [0, 1) from the parts."""
    h = hashlib.sha256(json.dumps(parts).encode()).hexdigest()
    return int(h[:12], 16) / 16 ** 12


def requests():
    """1,200 interactive requests. Each says what a correct answer needs."""
    rng = random.Random(62)
    out, faq_questions = [], []
    weights = [("faq", 0.45), ("order_status", 0.25), ("refund", 0.20), ("complaint", 0.10)]
    for i in range(1200):
        x, route = rng.random(), None
        for name, w in weights:
            if x < w:
                route = name
                break
            x -= w
        route = route or "complaint"
        if route == "faq" and faq_questions and rng.random() < 0.35:
            question = rng.choice(faq_questions)          # the same question again, as people do
        else:
            question = f"{route}-q{i}"
            if route == "faq":
                faq_questions.append(question)
        r = {
            "id": f"r{i:04d}", "route": route, "question": question,
            "difficulty": round(_u("d", question), 3),
            "history": rng.choice([0, 0, 1, 2, 3, 4, 6, 8, 10, 12]),
            "needs_turns": 0,
            "answer_rank": 0 if route == "order_status" else rng.choice([1, 1, 1, 1, 2, 2, 3]),
            "output_tokens": {"faq": 140, "order_status": 90, "refund": 260, "complaint": 380}[route] + rng.randint(-30, 60),
            "runaway": rng.random() < 0.03,                 # the model rambles on and on
            "must_pass": False,
        }
        if r["history"]:
            r["needs_turns"] = min(r["history"], rng.choice([0, 0, 1, 1, 2, 3]))
        out.append(r)
    for r in out:
        if r["route"] in ("refund", "complaint") and r["difficulty"] < 0.9 and _u("must", r["id"]) < 0.08:
            r["must_pass"] = True
    return out


def nightly_jobs():
    """300 ticket summaries a night, nobody waiting for them."""
    return [{"id": f"n{i:03d}", "input_tokens": 3000 + (i * 37) % 1500, "output_tokens": 220} for i in range(300)]


def _call(model, input_tokens, cached_tokens, output_tokens):
    m = MODELS[model]
    cost = ((input_tokens - cached_tokens) * m["input"] + cached_tokens * m["cached_input"]
            + output_tokens * m["output"]) / 1e6
    seconds = m["ttft"] + input_tokens * m["prefill"] * (0.5 if cached_tokens else 1) + output_tokens / m["tps"]
    return cost, seconds


def simulate(config):
    """Run the week's traffic under `config`. Returns totals and one row per request."""
    rows, seen, cached_model = [], {}, set()
    for r in requests():
        rc = config["routes"][r["route"]]
        key = (r["route"], r["question"])
        if config.get("response_cache") and key in seen:
            prior = seen[key]
            rows.append({**prior, "id": r["id"], "cost": 0.0, "seconds": CACHE_HIT_SECONDS, "cache_hit": True,
                         "must_pass": r["must_pass"]})
            continue
        turns = min(r["history"], rc["history_turns"])
        k = rc["top_k"] if r["answer_rank"] else 0
        input_tokens = SYSTEM_TOKENS + turns * TURN_TOKENS + k * CHUNK_TOKENS + QUESTION_TOKENS
        wanted = 2500 if r["runaway"] else r["output_tokens"]
        output = min(wanted, rc["max_output_tokens"])
        context_ok = turns >= r["needs_turns"] and k >= r["answer_rank"] and output >= r["output_tokens"]

        def run(model):
            cached = SYSTEM_TOKENS if config.get("prompt_caching") and model in cached_model else 0
            cached_model.add(model)
            c, s = _call(model, input_tokens, cached, output)
            skill = LARGE_SKILL if model == "large" else SMALL_SKILL[r["route"]]
            return c, s, context_ok and r["difficulty"] < skill

        if rc["model"] == "cascade":
            c, s, ok = run("small")
            confidence = 1 - r["difficulty"] * 0.8 / SMALL_SKILL[r["route"]] + (_u("c", r["id"]) - 0.5) * 0.5
            escalated = confidence < rc.get("cascade_threshold", 0.5)
            if escalated:
                c2, s2, ok = run("large")
                c, s = c + c2, s + s2
            used = "large" if escalated else "small"
        else:
            c, s, ok = run(rc["model"])
            used = rc["model"]
        row = {"id": r["id"], "route": r["route"], "model": used, "cost": c, "seconds": s, "correct": ok,
               "must_pass": r["must_pass"], "cache_hit": False}
        seen[key] = row
        rows.append(row)
    nightly = 0.0
    for j in nightly_jobs():
        c, _ = _call("large", j["input_tokens"], 0, j["output_tokens"])
        nightly += c * (BATCH_DISCOUNT if config.get("nightly_batch") else 1)
    secs = sorted(x["seconds"] for x in rows)
    p95 = secs[int(0.95 * (len(secs) - 1))]
    quality = {route: round(100 * sum(x["correct"] for x in rows if x["route"] == route)
                            / max(1, sum(x["route"] == route for x in rows)), 1) for route in ROUTES}
    return {
        "cost": round(sum(x["cost"] for x in rows) + nightly, 4),
        "interactive_cost": round(sum(x["cost"] for x in rows), 4),
        "nightly_cost": round(nightly, 4),
        "p95_seconds": round(p95, 2),
        "quality": round(100 * sum(x["correct"] for x in rows) / len(rows), 1),
        "quality_by_route": quality,
        "must_pass_failed": sorted(x["id"] for x in rows if x["must_pass"] and not x["correct"]),
        "cache_hits": sum(x["cache_hit"] for x in rows),
        "rows": rows,
    }


if __name__ == "__main__":
    s = simulate(BASELINE)
    print({k: v for k, v in s.items() if k != "rows"})
