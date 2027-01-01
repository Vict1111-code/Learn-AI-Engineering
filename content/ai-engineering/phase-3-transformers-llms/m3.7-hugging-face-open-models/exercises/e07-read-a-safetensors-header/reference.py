import json
import struct

DTYPE_BYTES = {"F64": 8, "F32": 4, "F16": 2, "BF16": 2, "I64": 8, "I32": 4, "I16": 2, "I8": 1, "U8": 1, "BOOL": 1}


def read_header(data):
    if len(data) < 8:
        raise ValueError("a safetensors file starts with 8 bytes of header length")
    (n,) = struct.unpack("<Q", data[:8])
    if 8 + n > len(data):
        raise ValueError("the header is longer than the file")
    try:
        header = json.loads(data[8:8 + n].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise ValueError(f"the header is not valid JSON: {e}") from None
    metadata = header.pop("__metadata__", {})
    return header, metadata


def _numbers(shape):
    count = 1
    for s in shape:
        count *= s
    return count


def count_parameters(tensors):
    return sum(_numbers(t["shape"]) for t in tensors.values())


def bytes_by_dtype(tensors):
    out = {}
    for t in tensors.values():
        out[t["dtype"]] = out.get(t["dtype"], 0) + _numbers(t["shape"]) * DTYPE_BYTES[t["dtype"]]
    return out


def problems(tensors, data_bytes):
    bad = set()
    for name, t in tensors.items():
        begin, end = t["data_offsets"]
        size = DTYPE_BYTES.get(t["dtype"])
        if size is None or end - begin != _numbers(t["shape"]) * size or end > data_bytes:
            bad.add(name)
    position = 0
    for begin, end in sorted(tuple(t["data_offsets"]) for t in tensors.values()):
        if begin != position:
            bad.add("<gaps>")
        position = max(position, end)
    if position != data_bytes:
        bad.add("<gaps>")
    return sorted(bad)
