DEFAULTS = {"do_sample": False, "temperature": 1.0, "top_k": 50, "top_p": 1.0,
            "max_new_tokens": 20, "repetition_penalty": 1.0}
SAMPLING_ONLY = ("temperature", "top_k", "top_p")


def effective(generation_config, call):
    raise NotImplementedError


def ignored(settings):
    raise NotImplementedError


def differences(run_a, run_b, allowed=("model",)):
    raise NotImplementedError


def comparable(run_a, run_b):
    raise NotImplementedError
