import pytest
from solution import conv2d_params, dense_params, embedding_params, summary, training_bytes


def test_dense():
    assert dense_params(6, 16) == 112
    assert dense_params(6, 16, bias=False) == 96
    assert dense_params(4096, 4096) == 16_781_312


def test_convolution_and_embedding():
    assert conv2d_params(3, 16, 3) == 448
    assert conv2d_params(16, 32, 5, bias=False) == 12_800
    assert embedding_params(50_000, 768) == 38_400_000


def test_the_summary_on_paper():
    assert summary([6, 16, 8, 3]) == [("dense_1", 16, 112), ("dense_2", 8, 136), ("dense_3", 3, 27), ("total", None, 275)]


def test_a_single_layer_and_bad_sizes():
    assert summary([5, 1]) == [("dense_1", 1, 6), ("total", None, 6)]
    for bad in ([10], [], [4, 0, 2]):
        with pytest.raises(ValueError):
            summary(bad)


def test_the_mnist_mlp():
    assert summary([784, 256, 256, 10])[-1][2] == 269_322


def test_training_bytes():
    assert training_bytes(275) == 4_400
    assert training_bytes(275, "momentum") == 3_300
    assert training_bytes(275, "sgd") == 2_200
    assert training_bytes(124_000_000) == 1_984_000_000           # example 1 of this module: 1.984 GB
    with pytest.raises(ValueError):
        training_bytes(10, "lion")
