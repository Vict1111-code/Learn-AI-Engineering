import math


class BlockAllocator:
    def __init__(self, total_blocks, block_size=16):
        self.total = total_blocks
        self.block_size = block_size

    def free_blocks(self):
        raise NotImplementedError

    def add(self, seq_id, prompt_tokens):
        raise NotImplementedError

    def append(self, seq_id, n=1):
        raise NotImplementedError

    def release(self, seq_id):
        raise NotImplementedError

    def wasted_slots(self):
        raise NotImplementedError


def reserved_waste(lengths, max_len):
    raise NotImplementedError
