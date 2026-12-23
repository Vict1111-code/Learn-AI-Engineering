# E03. One key, for one owner

**Scenario.** A developer writes a small script that makes a key and saves it as `academy.key`. It works. Three months later, he runs it again, *"only to check something"*. It works again. Now there is a new key. The old one is gone, and with it the possibility to sign anything as the academy. Nobody notices until Monday.

**Task.** Write three functions:

1. `new_seed()` returns 32 random bytes from the **secure** random source of the operating system.
2. `save_key(path, seed)` writes the seed as 64 hex characters and one line break. The file must be made for the owner only (mode `0o600`), **from the first moment**. If the file is already there, raise a `FileExistsError` and change nothing. If the seed is not exactly 32 bytes, raise a `ValueError` and make no file.
3. `load_key(path)` returns the 32 bytes. If the content is not a key, raise a `ValueError` whose message contains the **path**, and **nothing of the content**.

**Hints.** `open(path, "x")` refuses to overwrite, but it makes a file that others can often read. `os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)` does both. It returns a number, and `os.fdopen(number, "w")` turns this into a normal file. For the random bytes, look at the module `secrets`. In `load_key`, write `from None` after your `raise`, because otherwise the first error, with the content in it, travels along.

**What if** you made the file first and changed its mode afterwards? Then there is a short moment in which everybody on the computer can read it. A program that waits for exactly this moment needs only one.

**This is a piece of the project.** It is `keygen`, almost complete. (On Windows, the mode does nothing. There, the user folder protects the file.)
