import json
import struct

import pytest
from solution import bytes_by_dtype, count_parameters, problems, read_header

# A tiny invented model: 10 tokens, width 4, one layer.
TENSORS = {
    "embed.weight": {"dtype": "BF16", "shape": [10, 4], "data_offsets": [0, 80]},
    "layer0.attn.weight": {"dtype": "BF16", "shape": [4, 12], "data_offsets": [80, 176]},
    "layer0.norm.weight": {"dtype": "F32", "shape": [4], "data_offsets": [176, 192]},
    "step": {"dtype": "I64", "shape": [], "data_offsets": [192, 200]},
}


def make_file(tensors, metadata=None, data_bytes=None):
    header = dict(tensors)
    if metadata is not None:
        header["__metadata__"] = metadata
    raw = json.dumps(header).encode()
    size = data_bytes if data_bytes is not None else max(t["data_offsets"][1] for t in tensors.values())
    return struct.pack("<Q", len(raw)) + raw + bytes(size)


def test_read_the_header():
    tensors, meta = read_header(make_file(TENSORS, {"format": "pt"}))
    assert tensors == TENSORS and meta == {"format": "pt"}
    assert read_header(make_file(TENSORS))[1] == {}


def test_broken_files():
    good = make_file(TENSORS)
    for data in [b"1234", struct.pack("<Q", 10 ** 6) + b"{}", struct.pack("<Q", 5) + b"{oops"]:
        with pytest.raises(ValueError):
            read_header(data)
    assert read_header(good)[0] == TENSORS


def test_count_and_bytes():
    assert count_parameters(TENSORS) == 40 + 48 + 4 + 1
    assert bytes_by_dtype(TENSORS) == {"BF16": 176, "F32": 16, "I64": 8}


def test_a_good_file_has_no_problems():
    assert problems(TENSORS, 200) == []


def test_wrong_sizes_and_gaps():
    broken = dict(TENSORS)
    broken["layer0.norm.weight"] = {"dtype": "F32", "shape": [4], "data_offsets": [176, 188]}
    assert problems(broken, 200) == ["<gaps>", "layer0.norm.weight"]
    assert problems(TENSORS, 240) == ["<gaps>"], "40 bytes at the end belong to nobody"
    odd = {"x": {"dtype": "F8_E9", "shape": [2], "data_offsets": [0, 2]}}
    assert problems(odd, 2) == ["x"]


def test_overlap():
    twice = {"a": {"dtype": "U8", "shape": [4], "data_offsets": [0, 4]},
             "b": {"dtype": "U8", "shape": [4], "data_offsets": [2, 6]}}
    assert problems(twice, 6) == ["<gaps>"]
