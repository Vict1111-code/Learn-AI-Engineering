import json
import struct

DTYPE_BYTES = {"F64": 8, "F32": 4, "F16": 2, "BF16": 2, "I64": 8, "I32": 4, "I16": 2, "I8": 1, "U8": 1, "BOOL": 1}


def read_header(data):
    """(tensors, metadata) from the bytes of a safetensors file."""
    raise NotImplementedError


def count_parameters(tensors):
    raise NotImplementedError


def bytes_by_dtype(tensors):
    raise NotImplementedError


def problems(tensors, data_bytes):
    raise NotImplementedError
