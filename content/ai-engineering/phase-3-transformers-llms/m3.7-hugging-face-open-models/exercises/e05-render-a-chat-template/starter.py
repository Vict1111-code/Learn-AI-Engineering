SMOL_SYSTEM = "You are a helpful AI assistant named SmolLM, trained by Hugging Face"
ROLES = ("system", "user", "assistant")
MARKERS = ("<|im_start|>", "<|im_end|>", "<|system|>", "<|user|>", "<|assistant|>", "</s>")


def render_chatml(messages, add_generation_prompt=False, default_system=SMOL_SYSTEM):
    raise NotImplementedError


def render_zephyr(messages, add_generation_prompt=False):
    raise NotImplementedError


def overhead(messages, render):
    raise NotImplementedError


def leaks(answer):
    raise NotImplementedError
