# E05. Sign and check

**Scenario.** The fingerprint list from exercise 2 has one weakness: whoever can change the files can also change the list. Now you close this hole. Mrs. Agbo signs, and the whole world can check, without being able to sign.

**Task.** You use Ed25519 from the package `cryptography`. It works in this page. Write three functions. Everything that people see is hex:

1. `public_key(seed)` takes the 32-byte seed (the private key) and returns the public key as 64 hex characters.
2. `sign(seed, message)` returns the signature of the bytes `message` as 128 hex characters.
3. `check(public, message, signature)` returns `True` or `False`. `public` and `signature` are hex texts that came from **outside**. If they are damaged, too short, or no hex at all, the answer is `False`, and not a crash.

**Hints.**

```text
Ed25519PrivateKey.from_private_bytes(seed)      .sign(message)      .public_key()
Ed25519PublicKey.from_public_bytes(b)           .verify(signature, message)
.public_bytes_raw()
```

`verify` returns **nothing** if everything is right, and raises `InvalidSignature` if it is not. This surprises everybody once. A public key with the wrong length raises a `ValueError`.

**What if** you wrote `if key.verify(signature, message):`? Then every *good* signature would be refused, because "nothing" counts as false. And if somebody "repairs" this with a wide `except: return True`, every false one is accepted. *Test both sides, always.*

**This is a piece of the project.** With this, `sign` and half of `verify` are ready. The tests use a value from the official document (RFC 8032), so your signatures are the same as everybody else's in the world.
