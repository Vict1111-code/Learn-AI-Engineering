# E03. A small Sigma

**Scenario.** A Sigma rule is a few lines of YAML that say "this is what the attack looks like in a log". Thousands of
them are shared for free, and tools translate them for every log system. Kola has no such tool yet. Emeka asks you
for the heart of one: given the `detection` part of a rule, already read from YAML, and one event, does the rule fire?

**Task.** Write `matches(detection, event)`. `detection` is a dictionary with named **selections** and a `condition`:

```text
{"selection": {"Image|endswith": "\\vssadmin.exe", "CommandLine|contains|all": ["delete", "shadows"]},
 "filter": {"User": "KOLA\\SYSTEM"},
 "condition": "selection and not filter"}
```

**A selection**

- A mapping: **every** field in it must fit (and).
- A list of mappings: **one** of them is enough (or).
- A list of values for one field: **one** value is enough (or), unless the modifier `all` says every one.
- A field name with dots, like `requestParameters.bucketName`, looks inside nested dictionaries. A field that is
  missing never fits, except when the rule asks for the value `None` (in YAML: `null`).
- Text is compared **without capital letters**. A plain value must be the whole text, and in it `*` means any letters
  and `?` one letter. The modifiers `contains`, `startswith` and `endswith` mean what they say. Numbers and `True` /
  `False` are compared as their text, so the rule's `false` fits the event's `False`.

**The condition** has selection names, `and`, `or`, `not`, brackets, and `1 of selection_*`, `all of selection_*` or
`1 of them`. `not` is stronger than `and`, and `and` is stronger than `or`, as in Python.

**Hints.** `fnmatch.fnmatchcase(text.lower(), pattern.lower())` does the wildcards. `contains` is the same as
`*value*`. For the condition, the easiest safe way is to replace every selection, and every `1 of ...`, by `True` or
`False`, check that only `True`, `False`, `and`, `or`, `not` and brackets are left, and then let Python's `eval` do the
rest with no names: `eval(text, {"__builtins__": {}}, {})`. Never `eval` a condition that still contains something else.

**What if** values were compared with capital letters? `VSSADMIN.EXE` and `vssadmin.exe` are the same program on
Windows. The rule misses the attack, and nobody notices, because a rule that never fires looks just like a quiet night.

**What if** a list of values meant all of them? Then `[delete, resize]` would need both words, and a rule meant for
two attacks catches none.

**This is a piece of the project.** It is the core of `engines.py`, which runs your rules on two nights.
