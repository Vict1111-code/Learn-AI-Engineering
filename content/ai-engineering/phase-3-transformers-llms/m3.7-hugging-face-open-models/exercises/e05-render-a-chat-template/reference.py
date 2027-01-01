SMOL_SYSTEM = "You are a helpful AI assistant named SmolLM, trained by Hugging Face"
ROLES = ("system", "user", "assistant")
MARKERS = ("<|im_start|>", "<|im_end|>", "<|system|>", "<|user|>", "<|assistant|>", "</s>")


def _check(messages):
    for m in messages:
        if m["role"] not in ROLES:
            raise ValueError(f"unknown role {m['role']!r}")


def render_chatml(messages, add_generation_prompt=False, default_system=SMOL_SYSTEM):
    _check(messages)
    if default_system is not None and (not messages or messages[0]["role"] != "system"):
        messages = [{"role": "system", "content": default_system}] + list(messages)
    text = "".join(f"<|im_start|>{m['role']}\n{m['content']}<|im_end|>\n" for m in messages)
    return text + ("<|im_start|>assistant\n" if add_generation_prompt else "")


def render_zephyr(messages, add_generation_prompt=False):
    _check(messages)
    text = "".join(f"<|{m['role']}|>\n{m['content']}</s>\n" for m in messages)
    return text + ("<|assistant|>\n" if add_generation_prompt else "")


def overhead(messages, render):
    return len(render(messages, add_generation_prompt=True)) - sum(len(m["content"]) for m in messages)


def leaks(answer):
    return sorted(m for m in MARKERS if m in answer)
