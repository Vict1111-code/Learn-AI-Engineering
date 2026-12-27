KEYS = ("input", "cache_read", "cache_write", "output")


def normalize_usage(provider, usage):
    if provider == "openai_responses":
        cached = (usage.get("input_tokens_details") or {}).get("cached_tokens") or 0
        return {"input": usage["input_tokens"] - cached, "cache_read": cached, "cache_write": 0, "output": usage["output_tokens"]}
    if provider == "openai_chat":
        cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
        return {"input": usage["prompt_tokens"] - cached, "cache_read": cached, "cache_write": 0, "output": usage["completion_tokens"]}
    if provider == "anthropic":
        return {"input": usage["input_tokens"], "cache_read": usage.get("cache_read_input_tokens") or 0,
                "cache_write": usage.get("cache_creation_input_tokens") or 0, "output": usage["output_tokens"]}
    raise ValueError(f"unknown provider: {provider}")


def cost(usage, prices):
    price = {"cache_read": prices["input"], "cache_write": prices["input"], **prices}
    return sum(usage[k] * price[k] for k in KEYS) / 1e6


class Ledger:
    def __init__(self):
        self.rows = []

    def add(self, label, provider, usage):
        self.rows.append((label, normalize_usage(provider, usage)))

    def totals(self):
        return {k: sum(u[k] for _, u in self.rows) for k in KEYS}

    def cache_hit_rate(self):
        t = self.totals()
        sent = t["input"] + t["cache_read"] + t["cache_write"]
        return t["cache_read"] / sent if sent else 0.0

    def by_label(self, prices):
        out = {}
        for label, u in self.rows:
            row = out.setdefault(label, {"calls": 0, "tokens": 0, "cost": 0.0})
            row["calls"] += 1
            row["tokens"] += sum(u.values())
            row["cost"] += cost(u, prices)
        return out
