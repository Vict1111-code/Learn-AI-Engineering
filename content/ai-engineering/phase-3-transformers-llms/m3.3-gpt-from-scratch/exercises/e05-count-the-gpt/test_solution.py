import math

import pytest
from solution import block_params, first_loss, gpt_params, hidden_size, table_share, training_memory_mb


def test_hidden_size():
    assert hidden_size(192) == 512 and hidden_size(64) == 176 and hidden_size(384) == 1024
    assert hidden_size(100, multiple=64) == 320


def test_block_params():
    assert block_params(192) == 442_752
    assert block_params(64) == 4 * 64 * 64 + 3 * 64 * 176 + 128


def test_the_lesson_model():
    tied = gpt_params(4096, 192, 4)
    assert tied == 2_557_632
    assert gpt_params(4096, 192, 4, tied=False) - tied == 786_432
    assert round(gpt_params(4096, 192, 4, tied=False) / 1e6, 1) == 3.3


def test_memory():
    assert training_memory_mb(2_557_632) == pytest.approx(40.922112)
    assert training_memory_mb(1_000_000, bytes_per_param=2) == 2.0


def test_table_share():
    small = table_share(4096, 192, 4)
    big_vocab = table_share(50_000, 192, 4)
    assert small == pytest.approx(786_432 / 2_557_632)
    assert big_vocab > 0.8 > small
    assert table_share(4096, 192, 4, tied=False) > small


def test_first_loss():
    assert first_loss(4096) == pytest.approx(8.3178, abs=1e-4)
    assert first_loss(65) == pytest.approx(math.log(65))
