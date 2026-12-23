# Worked examples: from one byte to an answer for an employer

The examples follow a small academy through one year. Each uses one or two lessons, and together they are what you do in the project.

## Example 1. Real life: the amount on the green screen

**The question.** The payment page got three messages today. How much rice may leave the shop? USDC counts in millionths (6 decimals), and Ether has 18.

```python
def show(hex_amount, decimals):
    raw = int(hex_amount, 16)
    whole, rest = divmod(raw, 10**decimals)
    text = str(rest).zfill(decimals).rstrip("0")
    return f"{whole}.{text}" if text else str(whole)

print(show("0x0f4240", 6), "USDC")
print(show("0x01a13b8600", 6), "USDC")
print(show("0x016345785d8a0000", 18), "ETH")
print(show("0x01", 18), "ETH")
```

It prints:

```text
1 USDC
7000 USDC
0.1 ETH
0.000000000000000001 ETH
```

Look at `zfill`. Without it, 5 dollars and 7 millionths would become "5.7". *A lost zero is always somebody's money.* And there is no `float` in the whole function.

## Example 2. One page that protects a folder

**The question.** Mrs. Agbo wants to print **one** line on Friday evening, and on Monday see if anything in the folder has changed. One line, and not 340.

We hash every file, and then we hash the list of the hashes:

```python
import hashlib

def one_line(files):
    page = "".join(f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items()))
    return hashlib.sha256(page.encode()).hexdigest()

friday = {"ada.pdf": b"Ada, grade B", "musa.pdf": b"Musa, grade C", "ene.pdf": b"Ene, grade B"}
print("Friday:       ", one_line(friday)[:24])
print("other order:  ", one_line(dict(reversed(friday.items())))[:24])
print("Musa has an A:", one_line({**friday, "musa.pdf": b"Musa, grade A"})[:24])
print("a new file:   ", one_line({**friday, "virus.exe": b""})[:24])
```

It prints:

```text
Friday:        c246016b0b4cfb7fe1b5f9d8
other order:   c246016b0b4cfb7fe1b5f9d8
Musa has an A: 8c8d63a9b3aa837788ba2319
a new file:    d0313a5601982d08a9ce6f89
```

Why `sorted`? Because two computers can list a folder in two different orders, and then an honest folder would look changed. *What if* she also wants to know *which* file changed? Then she needs the whole page. The one line tells her that something is wrong, and the page tells her what. In module 2, you will see how Bitcoin does this for thousands of payments, with a tree of hashes.

## Example 3. A certificate that is changed in four ways

**The question.** Does the order of the questions matter? The academy asks: is the key ours, does the signature fit, is this the file?

```python
import hashlib
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

def text(c):
    return "\n".join(["certificate-v1", c["id"], c["name"], c["sha256"], ""]).encode()

def make(key, cert_id, name, pdf):
    c = {"id": cert_id, "name": name, "sha256": hashlib.sha256(pdf).hexdigest(), "key": key.public_key().public_bytes_raw().hex()}
    return {**c, "signature": key.sign(text(c)).hex()}

def answer(c, pdf, our_keys):
    if c["key"] not in our_keys:
        return "UNKNOWN SIGNER"
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(c["key"])).verify(bytes.fromhex(c["signature"]), text(c))
    except (InvalidSignature, ValueError):
        return "EDITED (the details)"
    return "GENUINE" if hashlib.sha256(pdf).hexdigest() == c["sha256"] else "EDITED (the file)"

academy, sunday = Ed25519PrivateKey.generate(), Ed25519PrivateKey.generate()
ours = {academy.public_key().public_bytes_raw().hex()}
pdf, better = b"Ada Obi, grade B", b"Ada Obi, grade A"
real = make(academy, "BSA-1", "Ada Obi", pdf)

print("as it was:              ", answer(real, pdf, ours))
print("a better PDF:           ", answer(real, better, ours))
print("... with its fingerprint:", answer({**real, "sha256": hashlib.sha256(better).hexdigest()}, better, ours))
print("signed by Cousin Sunday:", answer(make(sunday, "BSA-1", "Ada Obi", better), better, ours))
print("... under our name:     ", answer({**make(sunday, "BSA-1", "Ada Obi", better), "key": real["key"]}, better, ours))
```

It prints:

```text
as it was:               GENUINE
a better PDF:            EDITED (the file)
... with its fingerprint: EDITED (the details)
signed by Cousin Sunday: UNKNOWN SIGNER
... under our name:      EDITED (the details)
```

Read the fourth line again. The signature of Cousin Sunday is **perfect**. If the first question is missing, this answer is "GENUINE", and the whole system is worth nothing. It is the most important line of code in your project, and it contains no cryptography at all.

## Example 4. The whole way: twelve words to one address

**The question.** What does a wallet do in the second after you typed your words? Everything of lessons 2, 3 and 5, one after another. The function `keccak256` is long and ugly. *You do not need to read it.* Look at the last part.

```python
import hmac

p = 2**256 - 2**32 - 977
n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

def add(P, Q):
    if P is None or Q is None:
        return P or Q
    (x1, y1), (x2, y2) = P, Q
    if x1 == x2 and (y1 + y2) % p == 0:
        return None
    slope = 3 * x1 * x1 * pow(2 * y1, -1, p) if P == Q else (y2 - y1) * pow(x2 - x1, -1, p)
    x = (slope * slope - x1 - x2) % p
    return x, (slope * (x1 - x) - y1) % p

def public(k):
    result, P = None, G
    while k:
        if k & 1:
            result = add(result, P)
        P, k = add(P, P), k >> 1
    return result

def keccak256(data: bytes) -> bytes:
    """The hash function of Ethereum. No need to read it."""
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

def seed(phrase):
    block = hmac.digest(phrase.encode(), b"mnemonic\x00\x00\x00\x01", "sha512")
    total = int.from_bytes(block, "big")
    for _ in range(2047):
        block = hmac.digest(phrase.encode(), block, "sha512")
        total ^= int.from_bytes(block, "big")
    return total.to_bytes(64, "big")

def branch(key, chain, number):                    # one step on the tree of keys (BIP-32)
    if number >= 2**31:                            # written with a ' in the path
        data = b"\x00" + key.to_bytes(32, "big")
    else:
        x, y = public(key)
        data = bytes([2 + y % 2]) + x.to_bytes(32, "big")
    new = hmac.digest(chain, data + number.to_bytes(4, "big"), "sha512")
    return (int.from_bytes(new[:32], "big") + key) % n, new[32:]

# ---- the part to read ----
start = hmac.digest(b"Bitcoin seed", seed("abandon " * 11 + "about"), "sha512")
key, chain = int.from_bytes(start[:32], "big"), start[32:]
for number in (44 + 2**31, 60 + 2**31, 0 + 2**31, 0, 0):      # m/44'/60'/0'/0/0
    key, chain = branch(key, chain, number)
x, y = public(key)
print("0x" + keccak256(x.to_bytes(32, "big") + y.to_bytes(32, "big"))[-20:].hex())
```

It prints:

```text
0x9858effd232b4033e47d90003d41ec34ecaeda94
```

Type the same twelve words into any normal wallet *(on a test computer, never with money)*, and it shows this address. There is no server that knows it. There is only calculation. Now change one word, or the last `0` in the path into a `1`, and look at the result.

## Example 5. Tuesday, 8:10

**The question.** The laptop with the key is gone. Which of these four papers are still good? This is the decision that your `verify` makes for a stolen key.

```python
key = {"from": "2025-01-01", "until": "2025-06-17", "status": "stolen"}
issued = {"BSA-31": "aa11", "BSA-32": "bb22"}
cancelled = ["BSA-32"]

def judge(cert_id, date, fingerprint):
    if cert_id in cancelled:
        return "CANCELLED"
    if key["status"] == "stolen" and issued.get(cert_id) != fingerprint:
        return "UNKNOWN SIGNER, not on the public list"
    if not key["from"] <= date <= (key["until"] or "9999"):
        return "UNKNOWN SIGNER, the key was not in use"
    return "GENUINE"

for paper in [("BSA-31", "2025-03-14", "aa11"), ("BSA-32", "2025-03-14", "bb22"), ("BSA-77", "2025-03-20", "cc33"), ("BSA-31", "2025-03-14", "dd44")]:
    print(paper, judge(*paper))

key["status"] = "ended"                            # and if nobody had noticed the theft?
print("not noticed:", judge("BSA-77", "2025-03-20", "cc33"))
```

It prints:

```text
('BSA-31', '2025-03-14', 'aa11') GENUINE
('BSA-32', '2025-03-14', 'bb22') CANCELLED
('BSA-77', '2025-03-20', 'cc33') UNKNOWN SIGNER, not on the public list
('BSA-31', '2025-03-14', 'dd44') UNKNOWN SIGNER, not on the public list
not noticed: GENUINE
```

The last line is the uncomfortable one. As long as nobody *notices* the theft, the thief's paper is genuine. This is question 5 from lesson 6: *how would we know?* An academy that compares its list with the certificates that employers ask about has a chance. A program alone does not.
