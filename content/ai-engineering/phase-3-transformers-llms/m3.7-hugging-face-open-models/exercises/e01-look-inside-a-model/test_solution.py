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


from solution import attention_on_first, continuation_logprob, next_tokens


def test_next_tokens(model, tok):
    got = next_tokens(model, tok, "The capital of Nigeria is", k=7)
    assert len(got) == 7 and all(isinstance(t, str) and isinstance(p, float) for t, p in got)
    probs = [p for _, p in got]
    assert probs == sorted(probs, reverse=True) and 0 < sum(probs) <= 1
    with torch.no_grad():
        ids = tok("The capital of Nigeria is", return_tensors="pt").input_ids
        want = model(ids).logits[0, -1].softmax(-1)
    best = int(want.argmax())
    assert got[0][0] == tok.decode([best]) and abs(got[0][1] - float(want[best])) < 1e-6


def test_next_tokens_default_and_no_gradients(model, tok):
    assert len(next_tokens(model, tok, "Thank you")) == 5
    assert all(p.grad is None for p in model.parameters())


def by_hand(model, tok, prompt, continuation):
    first, rest = tok(prompt).input_ids, tok(continuation, add_special_tokens=False).input_ids
    total, ids = 0.0, list(first)
    with torch.no_grad():
        for t in rest:
            total += float(model(torch.tensor([ids])).logits[0, -1].log_softmax(-1)[t])
            ids.append(t)
    return total


def test_continuation_logprob(model, tok):
    for prompt, cont in (("The capital of Nigeria is", " Abuja."), ("Here is", " a short story about a girl"), ("What", " is")):
        got = continuation_logprob(model, tok, prompt, cont)
        assert isinstance(got, float) and got < 0 and abs(got - by_hand(model, tok, prompt, cont)) < 1e-4


def test_longer_continuations_are_less_likely(model, tok):
    short = continuation_logprob(model, tok, "The farmers sold", " yams")
    long = continuation_logprob(model, tok, "The farmers sold", " yams and maize at the market")
    assert long < short


def test_empty_continuation(model, tok):
    with pytest.raises(ValueError):
        continuation_logprob(model, tok, "The capital", "")


def test_attention_on_first(model, tok):
    text = "The farmers sold yams and maize at the market in Makurdi."
    got = attention_on_first(model, tok, text)
    assert len(got) == 3 and all(isinstance(x, float) and 0 < x < 1 for x in got)
    ids = tok(text, return_tensors="pt").input_ids
    with torch.no_grad():
        att = model(ids, output_attentions=True).attentions
    assert abs(got[1] - float(att[1][0, :, 4:, 0].mean())) < 1e-6
    assert abs(attention_on_first(model, tok, text, skip=0)[0] - float(att[0][0, :, :, 0].mean())) < 1e-6
