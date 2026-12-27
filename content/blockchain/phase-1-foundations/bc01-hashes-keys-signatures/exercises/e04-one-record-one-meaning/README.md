# E04. One record, one meaning

**Scenario.** A signature protects bytes. Which bytes? A young developer joins the fields together: `name + course + grade`. It works in the demo. Then a student named "Ada" finds out that her certificate says exactly the same bytes as another one, and she likes the other one better.

**Task.** Write two functions:

1. `trick()` returns **two different** tuples `(name, course, grade)` that give the same text when somebody only joins them (`"".join(...)`). All six parts must be real text and not empty. *First break it, then repair it.*
2. `record(cert)` returns the bytes that will be signed. `cert` is a dictionary with `id`, `name`, `course`, `issued` and `sha256`. The result is these six lines in UTF-8, each one ended by `\n`, also the last:

```text
certificate-v1
BSA-2026-0114
Ada Obi
Web development
2026-07-31
ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
```

Raise a `ValueError` that contains the **name of the field** if:

- `id` is not 1 to 40 letters (A to Z, a to z), digits or hyphens,
- `name` or `course` is empty, begins or ends with a space, or contains something that cannot be printed,
- `issued` is not a real date in the form `2026-07-31`,
- `sha256` is not 64 characters from `0-9` and `a-f`.

**Hints.** `re.fullmatch` looks at the whole text. (`re.match` with `$` allows a line break at the end. Yes, really.) `text.isprintable()` is `False` for line breaks and other invisible things. `date.fromisoformat` finds 30 February, but it also accepts `20260731`, so check the form too. And in Python, `\d` also accepts the digits of other alphabets. `[0-9]` does not.

**What if** a name could contain a line break? Then the name `"Ada\nMaster of Medicine"` puts a new line into the record. The course moves down, and the certificate says what the student wants, with a perfect signature.

**This is a piece of the project.** It is exactly the format of part 1. The word `certificate-v1` is there so that you can change the format one day, and so that nobody can use this signature for something else.
