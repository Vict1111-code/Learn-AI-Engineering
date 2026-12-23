import pytest
import torch
from tokenizers import Tokenizer, models, pre_tokenizers, decoders, trainers
from transformers import LlamaConfig, LlamaForCausalLM, PreTrainedTokenizerFast

TEXT = ["The capital of Nigeria is Abuja.", "The farmers sold yams and maize at the market in Makurdi.",
        "Here is a short story about a girl who sold oranges.", "What is the capital of Nigeria?", "Thank you very much."] * 20
TEMPLATE = ("{% for m in messages %}<|im_start|>{{ m['role'] }}\n{{ m['content'] }}<|im_end|>\n{% endfor %}"
            "{% if add_generation_prompt %}<|im_start|>assistant\n{% endif %}")


@pytest.fixture(scope="module")
def tok():
    raw = Tokenizer(models.BPE(unk_token="<unk>"))
    raw.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    raw.decoder = decoders.ByteLevel()
    raw.train_from_iterator(TEXT, trainers.BpeTrainer(vocab_size=300, special_tokens=["<unk>", "<|im_start|>", "<|im_end|>"],
                                                      initial_alphabet=pre_tokenizers.ByteLevel.alphabet(), show_progress=False))
    t = PreTrainedTokenizerFast(tokenizer_object=raw, unk_token="<unk>", eos_token="<|im_end|>", pad_token="<|im_end|>")
    t.chat_template = TEMPLATE
    return t


@pytest.fixture(scope="module")
def model(tok):
    torch.manual_seed(0)
    config = LlamaConfig(vocab_size=len(tok), hidden_size=32, intermediate_size=64, num_hidden_layers=3, num_attention_heads=4,
                         num_key_value_heads=2, max_position_embeddings=128, tie_word_embeddings=True,
                         eos_token_id=tok.eos_token_id, pad_token_id=tok.pad_token_id)
    m = LlamaForCausalLM._from_config(config, attn_implementation="eager").eval()
    with torch.no_grad():
        for p in m.parameters():
            p.mul_(8)                                         # sharper probabilities than at the start of training
    return m


from solution import chat_inputs, compare_settings, generate_text, greedy_by_hand

CHAT = [{"role": "user", "content": "What is the capital of Nigeria?"}]
GREEDY = dict(do_sample=False)
HOT = dict(do_sample=True, temperature=1.5, top_k=0, top_p=1.0)


def test_chat_inputs(tok):
    enc = chat_inputs(tok, CHAT)
    ids, mask = enc["input_ids"], enc["attention_mask"]
    assert ids.shape == mask.shape and ids.shape[0] == 1 and bool((mask == 1).all())
    text = tok.decode(ids[0])
    assert text.endswith("<|im_start|>assistant\n") and "What is the capital of Nigeria?" in text


def test_greedy_by_hand_equals_generate(model, tok):
    enc = chat_inputs(tok, CHAT)
    mine = greedy_by_hand(model, enc["input_ids"], 12)
    with torch.no_grad():
        theirs = model.generate(**enc, max_new_tokens=12, min_new_tokens=12, do_sample=False, pad_token_id=tok.pad_token_id)
    assert mine.shape == (1, enc["input_ids"].shape[1] + 12) and torch.equal(mine, theirs)


def test_generate_text_returns_only_the_new_text(model, tok):
    enc = chat_inputs(tok, CHAT)
    text = generate_text(model, tok, enc, 10, 0, **GREEDY)
    assert isinstance(text, str) and "What is the capital" not in text and "<|im_start|>" not in text


def test_the_same_seed_gives_the_same_text(model, tok):
    enc = chat_inputs(tok, CHAT)
    a, b = (generate_text(model, tok, enc, 15, 3, **HOT) for _ in range(2))
    others = {generate_text(model, tok, enc, 15, s, **HOT) for s in range(4, 9)}
    assert a == b and len(others | {a}) > 1


def test_compare_settings(model, tok):
    enc = chat_inputs(tok, CHAT)
    got = compare_settings(model, tok, enc, {"greedy": GREEDY, "hot": HOT}, seed=1, max_new_tokens=15)
    assert set(got) == {"greedy", "hot"} and got["greedy"] == generate_text(model, tok, enc, 15, 99, **GREEDY)
    assert got["hot"] == generate_text(model, tok, enc, 15, 1, **HOT)


def test_settings_are_passed_on_as_given(model, tok):
    enc = chat_inputs(tok, CHAT)
    quiet = compare_settings(model, tok, enc, {"forgot do_sample": dict(temperature=1.5), "greedy": GREEDY}, seed=5)
    assert quiet["forgot do_sample"] == quiet["greedy"]
