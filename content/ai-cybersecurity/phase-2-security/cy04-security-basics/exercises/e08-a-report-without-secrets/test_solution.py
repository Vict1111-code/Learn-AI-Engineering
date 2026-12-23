import copy

import pytest
from solution import report


def finding(**change):
    return {"title": "Any nurse can read every note", "risk": "high", "means": "All 14 staff can read private notes about patients.",
            "steps": ["Sign in as user A.", "Open /notes/2/edit, a note of user B."], "proof": "GET /notes/2/edit with session=eyJ1c2Vy answered 200",
            "repair": "Add the owner to the question in get_note.", **change}


WANTED = """# Findings

## 1. Any nurse can read every note

**Risk:** high

**What it means:** All 14 staff can read private notes about patients.

**See it yourself:**

1. Sign in as user A.
2. Open /notes/2/edit, a note of user B.

**Proof:** GET /notes/2/edit with session=[hidden] answered 200

**How to repair it:** Add the owner to the question in get_note."""


def test_exact_form():
    assert report([finding()]).strip() == WANTED


def test_the_worst_first_and_equal_ones_keep_their_order():
    got = report([finding(title=t, risk=r) for t, r in [("L1", "low"), ("M1", "medium"), ("H1", "high"), ("L2", "low"), ("H2", "high")]])
    assert [x for x in got.split("\n") if x.startswith("## ")] == ["## 1. H1", "## 2. H2", "## 3. M1", "## 4. L1", "## 5. L2"]


@pytest.mark.parametrize("text,wanted", [
    ("password=four+goats&name=ada", "password=[hidden]&name=ada"),
    ("Cookie: session=abc.def; theme=dark", "Cookie: session=[hidden]; theme=dark"),
    ("PASSWORD=Secret1 worked", "PASSWORD=[hidden] worked"),
    ("token=a1\nkey=b2", "token=[hidden]\nkey=[hidden]"),
    ("api_key=zz9", "api_key=[hidden]"),
    ("password= was empty", "password= was empty"),
    ("the password was weak", "the password was weak"),
])
def test_secrets_are_hidden(text, wanted):
    assert f"**Proof:** {wanted}" in report([finding(proof=text)])


@pytest.mark.parametrize("part", ["title", "means", "repair"])
def test_secrets_are_hidden_everywhere(part):
    assert "h4ck" not in report([finding(**{part: "see token=h4ck here"})])


def test_secrets_are_hidden_in_the_steps():
    assert "2. Open /reset?token=[hidden]" in report([finding(steps=["Wait.", "Open /reset?token=h4ck"])])


@pytest.mark.parametrize("part", ["title", "risk", "means", "steps", "proof", "repair"])
def test_missing_parts_are_loud(part):
    f = finding()
    del f[part]
    with pytest.raises(ValueError, match=part):
        report([finding(), f])
    with pytest.raises(ValueError, match=part):
        report([finding(**{part: [] if part == "steps" else ""})])


@pytest.mark.parametrize("risk", ["critical", "High", "hgih"])
def test_only_three_words(risk):
    with pytest.raises(ValueError, match="risk"):
        report([finding(risk=risk)])


def test_nothing_found():
    assert report([]).strip() == "# Findings\n\nNothing was found. That does not mean that there is nothing."


def test_your_notes_are_not_changed():
    given = [finding(risk="low"), finding(steps=["password=1"])]
    before = copy.deepcopy(given)
    report(given)
    assert given == before
