import pytest
from solution import card_header, kv_bytes_per_token, license_answer, parameters_from_config, weights_gb

# From config.json of HuggingFaceTB/SmolLM2-135M and Qwen/Qwen2.5-0.5B-Instruct (only the fields that matter here).
SMOL = {"model_type": "llama", "hidden_size": 576, "num_hidden_layers": 30, "num_attention_heads": 9, "num_key_value_heads": 3,
        "intermediate_size": 1536, "vocab_size": 49152, "tie_word_embeddings": True, "attention_bias": False}
QWEN = {"model_type": "qwen2", "hidden_size": 896, "num_hidden_layers": 24, "num_attention_heads": 14, "num_key_value_heads": 2,
        "intermediate_size": 4864, "vocab_size": 151936, "tie_word_embeddings": True}
CARD = """---
library_name: transformers
license: apache-2.0
language:
- en
base_model:
  - HuggingFaceTB/SmolLM2-135M
pipeline_tag: text-generation
tags:
- safetensors
- "onnx"
---

# SmolLM2

A small model: key: value lines down here are not part of the header.
"""


def test_card_header():
    h = card_header(CARD)
    assert h["license"] == "apache-2.0" and h["pipeline_tag"] == "text-generation" and h["library_name"] == "transformers"
    assert h["language"] == ["en"] and h["base_model"] == ["HuggingFaceTB/SmolLM2-135M"] and h["tags"] == ["safetensors", "onnx"]
    assert "A small model" not in str(h)


def test_card_without_header():
    assert card_header("# Just a title\nlicense: mit\n") == {} and card_header("") == {}
    assert card_header('---\nlicense: "mit"\n---\n') == {"license": "mit"}


@pytest.mark.parametrize("license, commercial, want", [
    ("apache-2.0", True, "yes"), ("MIT", True, "yes"), ("bsd-3-clause", False, "yes"),
    ("cc-by-nc-4.0", True, "no"), ("cc-by-nc-sa-4.0", True, "no"), ("cc-by-nc-4.0", False, "yes"),
    ("other", True, "read the terms"), ("llama3.1", True, "read the terms"), ("gemma", False, "read the terms"), (None, True, "read the terms"),
])
def test_license_answer(license, commercial, want):
    header = {} if license is None else {"license": license}
    assert license_answer(header, commercial) == want


def test_parameters_match_the_real_models():
    assert parameters_from_config(SMOL) == 134_515_008
    assert parameters_from_config(QWEN) == 494_032_768


def test_untied_tables_and_explicit_head_dim():
    untied = dict(SMOL, tie_word_embeddings=False)
    assert parameters_from_config(untied) - parameters_from_config(SMOL) == 49152 * 576
    wide = dict(SMOL, head_dim=128)
    assert parameters_from_config(wide) - parameters_from_config(SMOL) == 30 * (2 * 576 * 9 * 64 + 2 * 576 * 3 * 64)
    assert parameters_from_config(dict(SMOL, attention_bias=True)) - parameters_from_config(SMOL) == 30 * (9 + 6) * 64


def test_kv_cache_and_weights():
    assert kv_bytes_per_token(SMOL) == 2 * 30 * 3 * 64 * 2 == 23_040
    assert kv_bytes_per_token(QWEN) == 12_288 and kv_bytes_per_token(QWEN, 1) == 6_144
    assert weights_gb(QWEN) == pytest.approx(0.988, abs=0.001) and weights_gb(QWEN, bits=4) == pytest.approx(0.247, abs=0.001)
    assert weights_gb(SMOL, bits=32) == pytest.approx(0.538, abs=0.001)
