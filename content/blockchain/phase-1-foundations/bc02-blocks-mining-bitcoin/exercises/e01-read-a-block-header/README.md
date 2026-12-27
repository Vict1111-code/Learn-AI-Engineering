# E01. Read a block header

**Scenario.** Tolu works at a payments start-up in Lagos. Her manager forwards a message from a customer: *"Your app says block 000000000019d6… is the first block of Bitcoin. My app shows the same block as 6fe28c0ab6f1b3…. Which one of you is lying?"* Neither. They are the same 32 bytes, written in two directions. Tolu has to explain this, and she has to make her own code read a header correctly, byte by byte.

**Task.** A Bitcoin block header is always **80 bytes**:

| Bytes | Field | How it is stored |
| --- | --- | --- |
| 0 to 3 | version | a whole number, 4 bytes, little-endian |
| 4 to 35 | hash of the previous block | 32 bytes, in the order of the computer |
| 36 to 67 | Merkle root of the transactions | 32 bytes, in the order of the computer |
| 68 to 71 | time | seconds since 1 January 1970, 4 bytes, little-endian |
| 72 to 75 | bits | the target in short form, 4 bytes, little-endian |
| 76 to 79 | nonce | the miner's counter, 4 bytes, little-endian |

The hash of a block is SHA-256 of SHA-256 of these 80 bytes. People write it, and the two 32-byte fields, with the bytes **in reverse order**. This is the habit of Bitcoin since 2009, and every explorer follows it.

Write two functions:

1. `read_header(raw)` takes 80 bytes and returns a dictionary with `version`, `prev`, `merkle`, `time`, `bits`, `nonce` and `hash`. `prev`, `merkle` and `hash` are hex text **in the order that people write**. The numbers are numbers. Raise a `ValueError` if `raw` is not exactly 80 bytes.
2. `make_header(version, prev, merkle, time, bits, nonce)` does the opposite. `prev` and `merkle` come in the order that people write. Return the 80 bytes.

**Hints.** `struct.unpack("<I", raw[0:4])` reads a little-endian number; `"<I"` is 4 bytes. `bytes.fromhex(text)[::-1]` turns written hex into the computer's order, and `raw[4:36][::-1].hex()` turns it back. For the hash: `hashlib.sha256(hashlib.sha256(raw).digest()).digest()`.

**What if** you forgot to reverse? Your app shows `6fe28c…` where every explorer in the world shows `000000…`. A customer pastes your hash into an explorer, finds nothing, and believes that the payment is fake. *Nothing is broken, and the trust is still gone.*

**This is a piece of the project.** The chain checker reads every header with `read_header`.
