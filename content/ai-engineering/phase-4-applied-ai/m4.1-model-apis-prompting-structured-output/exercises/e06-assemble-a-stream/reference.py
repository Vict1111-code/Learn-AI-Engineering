import statistics


def assemble(events):
    parts = []
    result = {"text": "", "stop": "interrupted", "input_tokens": None, "output_tokens": None,
              "first_token_at": None, "finished_at": 0.0, "complete": False}
    last_t = None
    for e in events:
        t = e["t"]
        if last_t is not None and t < last_t:
            raise ValueError(f"event at {t} comes after an event at {last_t}")
        last_t = t
        result["finished_at"] = t
        kind = e["type"]
        if kind == "text":
            if e["delta"] and result["first_token_at"] is None:
                result["first_token_at"] = t
            parts.append(e["delta"])
        elif kind == "usage":
            result["input_tokens"], result["output_tokens"] = e["input"], e["output"]
        elif kind == "stop":
            result["stop"] = e["reason"]
            break
        elif kind == "error":
            result["stop"] = "error"
            break
    result["text"] = "".join(parts)
    result["complete"] = result["stop"] == "end"
    return result


def stream_report(results):
    n = len(results)
    firsts = [r["first_token_at"] for r in results if r["first_token_at"] is not None]
    return {
        "calls": n,
        "complete_share": sum(r["complete"] for r in results) / n if n else 0.0,
        "cut_by_length": sum(r["stop"] == "length" for r in results),
        "median_first_token": statistics.median(firsts) if firsts else None,
    }
