import json


def to_openai(tools):
    return [{"type": "function", "name": t["name"], "description": t["description"], "parameters": t["schema"], "strict": True}
            for t in tools]


def to_anthropic(tools):
    return [{"name": t["name"], "description": t["description"], "input_schema": t["schema"]} for t in tools]


def calls_from_openai(response):
    calls = []
    for item in response.get("output", []):
        if item.get("type") == "function_call":
            try:
                args = json.loads(item["arguments"])
            except ValueError:
                raise ValueError(f"call {item['call_id']}: arguments are not valid JSON") from None
            calls.append({"id": item["call_id"], "name": item["name"], "args": args})
    return calls


def calls_from_anthropic(response):
    return [{"id": b["id"], "name": b["name"], "args": b["input"]} for b in response.get("content", []) if b.get("type") == "tool_use"]


def results_for_openai(results):
    return [{"type": "function_call_output", "call_id": r["id"], "output": ("ERROR: " if r["is_error"] else "") + r["content"]}
            for r in results]


def results_for_anthropic(results):
    return {"role": "user", "content": [{"type": "tool_result", "tool_use_id": r["id"], "content": r["content"], "is_error": r["is_error"]}
                                        for r in results]}


def done(provider, response):
    if provider == "openai":
        return not calls_from_openai(response)
    if provider == "anthropic":
        return response.get("stop_reason") != "tool_use" and not calls_from_anthropic(response)
    raise ValueError(f"unknown provider {provider}")
