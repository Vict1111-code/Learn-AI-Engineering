# E08. A report without secrets

**Scenario.** The test is over. You have your notes, in the order in which you found things, with passwords in between. Tomorrow at 9, Mrs. Bello gets the report. She will forward it to the owner, the nephew and the hosting company. You want a program that puts everything into the right order, notices if a part is missing, and *never* lets a secret through.

**Task.** Write `report(findings)`. Each finding is a dictionary:

```text
{"title": "Any nurse can read every note", "risk": "high",
 "means": "All 14 staff can read private notes about patients.",
 "steps": ["Sign in as user A.", "Open /notes/2/edit, a note of user B."],
 "proof": "GET /notes/2/edit with session=eyJ1c2Vy answered 200",
 "repair": "Add the owner to the question in get_note."}
```

Return a text in exactly this form, with one empty line between all parts:

```text
# Findings

## 1. Any nurse can read every note

**Risk:** high

**What it means:** All 14 staff can read private notes about patients.

**See it yourself:**

1. Sign in as user A.
2. Open /notes/2/edit, a note of user B.

**Proof:** GET /notes/2/edit with session=[hidden] answered 200

**How to repair it:** Add the owner to the question in get_note.
```

- **Order:** `high`, then `medium`, then `low`. Inside the same risk, keep the order that you were given. The numbers follow the *new* order.
- **Secrets:** in *every* text, not only in the proof, replace the value after `password=`, `session=`, `token=` and `key=` with `[hidden]`. Capital or small letters do not matter, and what stood before the `=` stays as it was. The value ends at a space, a line break, `&`, `;`, or the end.
- **Missing parts:** if one of the six parts is missing or empty, or the risk is none of the three words, raise a `ValueError` that contains the name of the part. (If the title is missing: `title`.)
- **No findings:** return `"# Findings\n\nNothing was found. That does not mean that there is nothing."`

**Hints.** The module `re` can search for patterns. This line does the whole job for a text:

```text
re.sub(r"(password|session|token|key)=[^\s&;]+", r"\1=[hidden]", text, flags=re.IGNORECASE)
```

Read it aloud: one of four words (remember it as number 1), then `=`, then one or more characters that are not a space, `&` or `;`. Replace this with number 1, `=`, and `[hidden]`. For the order, `sorted` with `key=["high", "medium", "low"].index` on the risk. `sorted` keeps equal ones in their old order. Build a list of parts, and join them with `"\n\n"`.

**What if** you masked only the proof? The secret in step 2, `Open /reset?token=...`, would go to three companies.

**What if** a finding without a repair were simply printed? Then the report says "you have a problem", and leaves Mrs. Bello alone with it. The program reminds *you*, before she has to.

**This is a piece of the project.** You use it, or its idea, for your own scan report.
