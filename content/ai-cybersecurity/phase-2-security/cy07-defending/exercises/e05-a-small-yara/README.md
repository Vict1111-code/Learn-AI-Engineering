# E05. A small YARA

**Scenario.** The antivirus on pos-01 collected two files that nobody knows. A hash tells you only whether a file is
*exactly* one that somebody has seen before. Change one byte, and the hash is new. YARA asks a better question: does
this file contain the pieces that this family of programs always carries? Its own header, its settings, the words of
its ransom note. Emeka wants the heart of such a scanner, so that he can test rules before he installs the real one.

**Task.** Write `scan(rule, data)`. `data` is the content of a file as `bytes`. `rule` is a dictionary:

```text
{"strings": {"$magic": {"hex": "4B 4C 41 42 01 00"},
             "$c_beacon": {"text": "beacon="},
             "$c_ext": {"text": "ext=.locked"},
             "$c_note": {"text": "note=READ_ME", "nocase": True}},
 "require": ["$magic"],
 "need": 2,
 "of": "$c_*",
 "max_size": 10240}
```

It returns `True` when all of this is true:

- every string named in `require` is in the file (missing `require` means none);
- at least `need` of the strings whose names fit `of` are in the file. `of` is a pattern like `$c_*`, and a missing
  `of` means every string. `need` can be a number, `"any"` or `"all"`, and a missing `need` means `"any"`;
- the file is smaller than `max_size` bytes, if the rule has one.

A **text** string is searched as its bytes in UTF-8. With `"nocase": True`, capital and small letters are the same.
A **hex** string is pairs like `4B 4C`, and `??` stands for any one byte.

**Hints.** Turn every string into a compiled `re` pattern of bytes: `re.escape(text.encode())`, with `re.I` for
nocase. For hex, `re.escape(bytes.fromhex(pair))` for each pair, and `b"."` for `??`, compiled with `re.S` so that
`.` also stands for a newline byte. `fnmatch.fnmatchcase(name, pattern)` picks the names for `of`.

**What if** the rule for the ransom note needed only the name of the note? The IT newsletter quotes that name, to warn
the staff. Your antivirus deletes the warning, and Emeka learns not to trust the alarm.

**What if** `??` in hex did not match a newline byte? One byte of the header is sometimes `0A`. The rule then misses
one sample in 256, and the misses look like luck.

**This is a piece of the project.** Your two YARA rules in `detections/` are written in the real syntax, and
`engines.py` reads them into the same idea.
