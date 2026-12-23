# E01. Is it the same address?

**Scenario.** Ngozi sells shoes online and pays her supplier with a stablecoin. The supplier's address came by WhatsApp in two lines, with a space in the middle. In her wallet, it stands in one line and with other capital letters. Is it the same? The wallet shows only `0xf39f…2266`, and that looks right. *"Looks right"* has cost people millions.

**Task.** Write three functions:

1. `to_bytes(text)` turns hex text into bytes. People copy badly, so spaces, line breaks and colons are allowed anywhere, a `0x` or `0X` at the front is optional, and capital letters do not matter. If anything else is in the text, or if half a byte is left over, raise a `ValueError`. An empty text is an error too.
2. `same(a, b)` says if two texts mean the same bytes.
3. `lookalikes(contacts, address)` gets the saved contacts as a dictionary (`{"Musa": "0x…"}`) and one address. Return the sorted list of names whose address **looks** the same in a wallet (same first 2 bytes and same last 2 bytes) but **is not** the same.

**Hints.** `"".join(text.split())` removes every kind of space. `bytes.fromhex()` does the rest, and it already raises a `ValueError` for you. But be careful: it also accepts an empty text. Once you have bytes, `b[:2]` and `b[-2:]` are easy.

**What if** you compared the texts instead of the bytes? Then `0xAB` and `0xab` would be different, and Ngozi's program would cry wolf every day. After a week, nobody reads the warning.

**This is a piece of the project.** There, keys and fingerprints arrive as hex, sometimes damaged, and one wrong character must be an error and never a guess.
