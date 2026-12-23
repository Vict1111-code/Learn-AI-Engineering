# E08. A file from a stranger

**Scenario.** Patients can upload a photo of their insurance card. Yesterday, two people sent `card.jpg`. Now Mr. Okoro has the insurance of a woman aged 28. While you look for the reason, you find four more problems in the same ten lines.

**Task.** Write three functions. `data` is always `bytes`, and `folder` is a `Path`.

1. `kind(data)` looks at the first bytes, and returns `"png"`, `"jpg"`, `"pdf"` or `None`.

   | Kind | It begins with |
   | --- | --- |
   | png | `89 50 4e 47 0d 0a 1a 0a` |
   | jpg | `ff d8 ff` |
   | pdf | `25 50 44 46 2d`, which is `%PDF-` |

2. `save(data, original_name, folder)` writes the file and returns `(stored, shown)`.
   - `stored` is a new random name: 32 hexadecimal characters, a dot, and the kind. For example `9f86…08.png`. *Nothing* in it comes from the visitor.
   - `shown` is the original name, only for people to read: what comes after the last `/` or `\`, every character that cannot be printed replaced by `_`, at most 100 characters, and `"file"` if nothing is left.
   - If the kind is unknown, or the file has more than 2,000,000 bytes, raise a `ValueError` with a sentence for the visitor, and write nothing.
   - An existing file is never replaced.
3. `find(stored, folder)` returns the `Path` of a file, or `None`. It accepts only names that look *exactly* like those that `save` makes, and only if the file exists.

**Hints.** `bytes.fromhex("89504e47")` and `data.startswith(...)`. `secrets.token_hex(16)` has 32 characters. `open(path, "xb")` refuses to replace a file. For the name: `original_name.replace("\\", "/").split("/")[-1]`. For `find`: `re.fullmatch(r"[0-9a-f]{32}\.(png|jpg|pdf)", stored)` checks the whole text. Do not use `match` with `$`: it accepts a line break at the end.

**What if** `find` simply joined folder and name? Then `../notes.db` is a "card".

**What if** you kept the original ending? Then a visitor decides about the last letters of a name on your computer. The ending comes from what you *saw*, and not from what he *said*.

**What this does not do:** a file can begin like a PNG and contain other things later. For more certainty, open the picture with a library and save it again. And ask for the owner before you show it. That is the job of the page.

**This is a piece of the project.** All three functions go into the booking site.
