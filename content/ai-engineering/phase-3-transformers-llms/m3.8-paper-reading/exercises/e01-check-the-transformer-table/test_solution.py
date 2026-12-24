import pytest
from solution import attention_params, feed_forward_params, layer_params, transformer_params, vocab_range

BASE = (6, 512, 2048, 8, 64, 64)  # N, d_model, d_ff, h, d_k, d_v from Table 3


def test_blocks():
    assert attention_params(512, 8, 64, 64) == 4 * 512 * 512 + 4 * 512 == 1_050_624
    assert attention_params(512, 8, 16, 64) == 2 * (512 * 128 + 128) + (512 * 512 + 512) + (512 * 512 + 512)
    assert feed_forward_params(512, 2048) == 2 * 512 * 2048 + 2048 + 512 == 2_099_712


def test_layers():
    assert layer_params(512, 2048, 8, 64, 64) == 3_152_384
    assert layer_params(512, 2048, 8, 64, 64, decoder=True) == 4_204_032


def test_whole_models():
    assert transformer_params(*BASE, vocab=37000) == 63_082_496
    assert transformer_params(6, 1024, 4096, 16, 64, 64, vocab=37000) == 214_245_376
    assert transformer_params(*BASE, vocab=0) == 44_138_496


def test_differences_between_rows_match_the_paper():
    # Table 3: N = 2 gives 36 million, N = 8 gives 80 million; d_ff 1024 gives 53, d_ff 4096 gives 90.
    layers = transformer_params(8, *BASE[1:], vocab=37000) - transformer_params(2, *BASE[1:], vocab=37000)
    wider = transformer_params(6, 512, 4096, 8, 64, 64, vocab=37000) - transformer_params(6, 512, 1024, 8, 64, 64, vocab=37000)
    assert abs(layers / 1e6 - (80 - 36)) < 1 and abs(wider / 1e6 - (90 - 53)) < 1


def test_implied_vocabulary():
    assert vocab_range(*BASE, reported_millions=65) == (39769, 41722)
    assert vocab_range(6, 1024, 4096, 16, 64, 64, reported_millions=213) == (35296, 36272)
    low, high = vocab_range(*BASE, reported_millions=65)
    assert not low <= 37000 <= high
