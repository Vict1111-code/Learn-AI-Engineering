import math


class BlockAllocator:
    def __init__(self, total_blocks, block_size=16):
        self.total = total_blocks
        self.block_size = block_size
        self.tokens = {}                      # sequence id -> tokens stored
        self.blocks = {}                      # sequence id -> blocks held

    def free_blocks(self):
        return self.total - sum(self.blocks.values())

    def _needed(self, tokens):
        return math.ceil(tokens / self.block_size)

    def add(self, seq_id, prompt_tokens):
        if seq_id in self.tokens or prompt_tokens < 1:
            raise ValueError("unknown or empty sequence")
        need = self._needed(prompt_tokens)
        if need > self.free_blocks():
            return False
        self.tokens[seq_id], self.blocks[seq_id] = prompt_tokens, need
        return True

    def append(self, seq_id, n=1):
        if seq_id not in self.tokens:
            raise KeyError(seq_id)
        need = self._needed(self.tokens[seq_id] + n) - self.blocks[seq_id]
        if need > self.free_blocks():
            return False
        self.tokens[seq_id] += n
        self.blocks[seq_id] += need
        return True

    def release(self, seq_id):
        self.tokens.pop(seq_id, None)
        return self.blocks.pop(seq_id, 0)

    def wasted_slots(self):
        return sum(self.blocks[s] * self.block_size - self.tokens[s] for s in self.tokens)


def reserved_waste(lengths, max_len):
    """Slots left empty when every sequence reserves room for max_len tokens up front."""
    return sum(max_len - n for n in lengths)
