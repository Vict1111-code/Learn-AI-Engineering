import pytest
from solution import leaks, overhead, render_chatml, render_zephyr

QUESTION = [{"role": "user", "content": "What is the capital of Nigeria?"}]


def test_the_same_text_as_smollm2():
    # What SmolLM2-135M-Instruct's own template printed in lesson 3.
    want = ("<|im_start|>system\nYou are a helpful AI assistant named SmolLM, trained by Hugging Face<|im_end|>\n"
            "<|im_start|>user\nWhat is the capital of Nigeria?<|im_end|>\n<|im_start|>assistant\n")
    assert render_chatml(QUESTION, add_generation_prompt=True) == want


def test_your_own_system_prompt_replaces_the_default():
    chat = [{"role": "system", "content": "You are Ada, a tutor."}] + QUESTION
    text = render_chatml(chat)
    assert text.startswith("<|im_start|>system\nYou are Ada, a tutor.<|im_end|>\n") and "SmolLM" not in text
    assert not text.endswith("<|im_start|>assistant\n")
    assert render_chatml(QUESTION, default_system=None) == "<|im_start|>user\nWhat is the capital of Nigeria?<|im_end|>\n"


def test_zephyr():
    chat = [{"role": "system", "content": "You are a friendly chatbot."}, {"role": "user", "content": "Hello, how are you?"}]
    assert render_zephyr(chat, add_generation_prompt=True) == (
        "<|system|>\nYou are a friendly chatbot.</s>\n<|user|>\nHello, how are you?</s>\n<|assistant|>\n")


def test_a_whole_conversation():
    chat = QUESTION + [{"role": "assistant", "content": "Abuja."}, {"role": "user", "content": "And of Ghana?"}]
    text = render_chatml(chat, add_generation_prompt=True, default_system=None)
    assert text.count("<|im_start|>") == 4 and text.count("<|im_end|>") == 3
    assert "<|im_start|>assistant\nAbuja.<|im_end|>\n<|im_start|>user\n" in text


def test_unknown_role():
    with pytest.raises(ValueError):
        render_zephyr([{"role": "tool", "content": "42"}])


def test_overhead():
    assert overhead(QUESTION, render_zephyr) == len("<|user|>\n</s>\n<|assistant|>\n")
    assert overhead(QUESTION, render_chatml) == len(render_chatml(QUESTION, True)) - len(QUESTION[0]["content"])
    assert overhead(QUESTION, render_chatml) > 100, "the hidden system prompt counts too"


def test_leaks():
    assert leaks("Abuja is the capital.") == []
    assert leaks("Abuja.<|im_end|>\n<|im_start|>user\nAnd Ghana?") == ["<|im_end|>", "<|im_start|>"]
    assert leaks("Fine, thanks</s><|user|>") == ["</s>", "<|user|>"]
