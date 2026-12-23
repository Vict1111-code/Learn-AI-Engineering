SPECIAL = {"<|system|>": 256, "<|user|>": 257, "<|assistant|>": 258, "<|end|>": 259}
PAD = 260
ROLE = {"system": "<|system|>", "user": "<|user|>", "assistant": "<|assistant|>"}


def encode_text(text):
    """Given. One token per byte. Special token strings must be removed before."""
    return list(text.encode("utf-8"))


def check(messages):
    raise NotImplementedError


def render(messages, add_generation_prompt=False):
    raise NotImplementedError


def encode_chat(messages):
    raise NotImplementedError


def fit(messages, max_tokens):
    raise NotImplementedError


def pack(examples, length):
    raise NotImplementedError


def trained_share(rows):
    raise NotImplementedError
