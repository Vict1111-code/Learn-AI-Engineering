# E02. Which file was changed?

**Scenario.** Mrs. Agbo keeps 340 certificates in a folder. On Monday, the computer was open in the hall for one hour. On Tuesday, somebody says: "One of them was changed." Which one? The names are the same, the sizes are the same, and nobody wants to read 340 certificates.

**Task.** Write three functions:

1. `fingerprint(path)` returns the SHA-256 of a file as 64 small hex characters. Read the file **in pieces**. A film of 8 GB must not go into the memory in one bite.
2. `make_list(folder)` returns a dictionary for **every** file in the folder and in all folders inside it: the path from the folder, with `/` between the parts, and its fingerprint.
3. `compare(old, folder)` takes an old list and looks at the folder again. Return a dictionary with four keys, each with a sorted list: `"changed"`, `"missing"`, `"new"`, and `"renamed"`. A renamed file is a pair `(old name, new name)`: the old name is gone, and a file with the same fingerprint has appeared. Renamed files do not appear in `missing` or `new`.

**Hints.** `hashlib.file_digest(f, "sha256")` reads in pieces for you, or use a loop with `f.read(65536)`. `Path(folder).rglob("*")` finds everything, also folders, so ask `is_file()`. `path.relative_to(folder).as_posix()` gives the name with `/`, even on Windows. In the tests, no two files have the same content.

**What if** the person who changed the file also changed your list? Then everything fits, and you sleep well for the wrong reason. Keep the list somewhere else, or sign it. That is lesson 4.

**This is a piece of the project.** `fingerprint` goes into `sign` and into `verify`.
