import json

FALLBACK = "Sorry, I could not finish this. A colleague will follow up."


def run_conversation(model, tools, user_text, max_steps=5, max_tokens=10_000):
    messages = [{"role": "user", "content": user_text}]
    seen, steps, tokens = set(), 0, 0

    def finish(status, answer=FALLBACK):
        return {"status": status, "answer": answer, "messages": messages, "steps": steps, "tokens": tokens}

    while True:
        turn = model(messages)
        messages.append(turn)
        steps += 1
        tokens += turn.get("tokens", 0)
        calls = turn.get("calls") or []
        if not calls:
            return finish("done", turn.get("text", ""))
        repeated = 0
        for call in calls:
            key = (call["name"], json.dumps(call["args"], sort_keys=True))
            if key in seen:
                repeated += 1
                content, err = {"error": "repeated call: you already have this result"}, True
            elif call["name"] not in tools:
                content, err = {"error": f"unknown tool {call['name']}"}, True
            else:
                try:
                    content, err = tools[call["name"]](**call["args"]), False
                except Exception as e:
                    content, err = {"error": f"{type(e).__name__}: {e}"}, True
            seen.add(key)
            messages.append({"role": "tool", "call_id": call["id"], "content": json.dumps(content, sort_keys=True), "is_error": err})
        if repeated == len(calls):
            return finish("stuck")
        if steps >= max_steps:
            return finish("step_limit")
        if tokens >= max_tokens:
            return finish("token_limit")
