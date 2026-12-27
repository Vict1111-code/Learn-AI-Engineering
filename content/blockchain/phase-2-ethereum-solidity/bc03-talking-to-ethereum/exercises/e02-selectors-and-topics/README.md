# E02. Selectors and topics

**Scenario.** A contract on Ethereum does not know function *names*. When your program asks the USDC contract "how many decimals do you have?", it sends 4 bytes: `0x313ce567`. When USDC tells the world that money moved, it writes a log whose first topic is 32 bytes: `0xddf252ad…`. Both come from **keccak-256**, Ethereum's hash function, applied to the text of the signature. Kofi, a developer in Kumasi, copied a selector from a forum, and his program called the wrong function for a week. He wants to compute them himself.

**Task.** `keccak256` is finished for you at the end of the file. Write three functions.

1. `canonical(signature)` cleans a signature the way Solidity does before it hashes it: no spaces, no parameter names, and the short types written in full (`uint` becomes `uint256`, `int` becomes `int256`). So `"transfer(address to, uint amount)"` becomes `"transfer(address,uint256)"`.
2. `selector(signature)` is `0x` and the first **4 bytes** of `keccak256` of the canonical text, as 8 small hex characters.
3. `topic(event_signature)` is `0x` and the full **32 bytes** of `keccak256` of the canonical event signature.

These are the values that every Ethereum tool agrees on:

| Signature | Value |
| --- | --- |
| `transfer(address,uint256)` | selector `0xa9059cbb` |
| `balanceOf(address)` | selector `0x70a08231` |
| `decimals()` | selector `0x313ce567` |
| `Transfer(address,address,uint256)` | topic `0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef` |

**Hints.** `"name(a b, c d)"`: split at the first `(`, remove the last `)`, split the inside at commas, keep only the first word of each part. Watch out for an empty list: `decimals()` has no parameters, and `"".split(",")` gives `[""]`.

**What if** you used Python's `hashlib.sha3_256`? It gives another result. Ethereum chose keccak-256 *before* NIST changed one padding byte and published SHA-3. Same family, different hash: `sha3_256(b"")` and `keccak256(b"")` have nothing in common. Many beginners lose a day here.

**What if** two different functions had the same 4 bytes? With only 2³² selectors, this can happen, and attackers have used it to make a malicious function look like an innocent one in a wallet's screen. A good tool shows the full signature, not only the 4 bytes.

**This is a piece of the project.** The watcher asks for `decimals()` with its selector, and filters logs by the topic of `Transfer`.
