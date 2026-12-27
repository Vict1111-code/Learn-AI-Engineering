FULL = {"uint": "uint256", "int": "int256"}


def canonical(signature: str) -> str:
    name, _, rest = signature.replace("\n", " ").partition("(")
    inside = rest.rsplit(")", 1)[0]
    types = [FULL.get(p.split()[0], p.split()[0]) for p in inside.split(",") if p.strip()]
    return f"{name.strip()}({','.join(types)})"


def selector(signature: str) -> str:
    return "0x" + keccak256(canonical(signature).encode()).hex()[:8]


def topic(event_signature: str) -> str:
    return "0x" + keccak256(canonical(event_signature).encode()).hex()


def keccak256(data: bytes) -> bytes:
    """Finished. The hash function of Ethereum. It is not the same as SHA3-256 in hashlib."""
    mask, lanes = (1 << 64) - 1, [0] * 25
    data += b"\x01" + b"\x00" * (-(len(data) + 1) % 136)
    data = data[:-1] + bytes([data[-1] | 0x80])
    for start in range(0, len(data), 136):
        for i in range(17):
            lanes[i] ^= int.from_bytes(data[start + 8 * i:start + 8 * i + 8], "little")
        r = 1
        for _ in range(24):
            c = [lanes[x] ^ lanes[x + 5] ^ lanes[x + 10] ^ lanes[x + 15] ^ lanes[x + 20] for x in range(5)]
            for i in range(25):
                d = c[(i + 1) % 5]
                lanes[i] ^= c[(i - 1) % 5] ^ (d << 1 | d >> 63) & mask
            x, y, moving = 1, 0, lanes[1]
            for t in range(24):
                x, y = y, (2 * x + 3 * y) % 5
                turn = (t + 1) * (t + 2) // 2 % 64
                lanes[x + 5 * y], moving = (moving << turn | moving >> (64 - turn)) & mask, lanes[x + 5 * y]
            for row in range(0, 25, 5):
                old = lanes[row:row + 5]
                for x in range(5):
                    lanes[row + x] = old[x] ^ ~old[(x + 1) % 5] & mask & old[(x + 2) % 5]
            for j in range(7):
                if r & 1:
                    lanes[0] ^= 1 << (2 ** j - 1)
                r = r << 1 ^ (0x171 if r & 0x80 else 0)
    return b"".join(lane.to_bytes(8, "little") for lane in lanes[:4])
