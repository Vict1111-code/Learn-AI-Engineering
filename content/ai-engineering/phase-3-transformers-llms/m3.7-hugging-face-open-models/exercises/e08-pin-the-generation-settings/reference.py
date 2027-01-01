DEFAULTS = {"do_sample": False, "temperature": 1.0, "top_k": 50, "top_p": 1.0,
            "max_new_tokens": 20, "repetition_penalty": 1.0}
SAMPLING_ONLY = ("temperature", "top_k", "top_p")


def effective(generation_config, call):
    return {**DEFAULTS, **generation_config, **call}


def ignored(settings):
    if settings.get("do_sample"):
        return []
    return sorted(k for k in SAMPLING_ONLY if k in settings and settings[k] != DEFAULTS[k])


def differences(run_a, run_b, allowed=("model",)):
    keys = (set(run_a) | set(run_b)) - set(allowed)
    return sorted(k for k in keys if k not in run_a or k not in run_b or run_a[k] != run_b[k])


def comparable(run_a, run_b):
    if differences(run_a, run_b):
        return False
    if run_a.get("do_sample"):
        return run_a.get("seed") is not None and run_b.get("seed") is not None
    return True
