def assemble(events):
    text = "".join(e.get("delta", "") for e in events)
    return {"text": text, "stop": "end", "input_tokens": None, "output_tokens": None,
            "first_token_at": None, "finished_at": 0.0, "complete": True}


def stream_report(results):
    raise NotImplementedError
