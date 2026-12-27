import pytest
from solution import chunk_document, parse_sections, window_chunks

POLICY = """Intro line before any heading.

# Lending policy
## Microloans
### Limits
First-time borrowers may borrow up to 500,000 naira.
Returning borrowers may borrow up to 1,500,000 naira.

Limits are reviewed every year.
### Repayment
Repay weekly over 12 to 26 weeks.
## Exclusions
These are never financed:

| Activity | Reason |
| Gambling | Policy |
| Weapons | Law |
| Crypto trading | Risk |
## Empty section
"""


def test_window_chunks():
    text = " ".join(f"w{i}" for i in range(1, 23))
    assert window_chunks(text, 10, 3) == [
        " ".join(f"w{i}" for i in range(1, 11)),
        " ".join(f"w{i}" for i in range(8, 18)),
        " ".join(f"w{i}" for i in range(15, 23)),
    ]
    assert window_chunks("a b c", 5, 1) == ["a b c"]
    assert window_chunks("", 5, 1) == []
    assert window_chunks("a b c d", 2, 0) == ["a b", "c d"]
    for bad in (-1, 5, 6):
        with pytest.raises(ValueError):
            window_chunks("a b", 5, bad)


def test_parse_sections():
    s = parse_sections(POLICY)
    assert s[0] == ([], ["Intro line before any heading."])
    assert s[1] == (["Lending policy", "Microloans", "Limits"],
                    ["First-time borrowers may borrow up to 500,000 naira.\nReturning borrowers may borrow up to 1,500,000 naira.",
                     "Limits are reviewed every year."])
    assert s[2] == (["Lending policy", "Microloans", "Repayment"], ["Repay weekly over 12 to 26 weeks."])
    assert s[3][0] == ["Lending policy", "Exclusions"] and len(s[3][1]) == 2
    assert len(s) == 4                           # the empty section is not listed


def test_chunks_carry_their_heading():
    chunks = chunk_document("lend", POLICY, max_words=40, overlap=5)
    by_heading = {c["heading"]: c for c in chunks}
    assert "Lending policy > Microloans > Repayment" in by_heading
    assert by_heading["Lending policy > Microloans > Repayment"]["text"] == "Repay weekly over 12 to 26 weeks."
    assert [c["id"] for c in chunks] == [f"lend#{i}" for i in range(len(chunks))]
    assert all(c["doc_id"] == "lend" for c in chunks)


def test_small_blocks_are_merged_within_a_section():
    chunks = chunk_document("lend", POLICY, max_words=40, overlap=5)
    limits = [c for c in chunks if c["heading"].endswith("Limits")]
    assert len(limits) == 1 and "reviewed every year" in limits[0]["text"] and "500,000" in limits[0]["text"]
    tight = [c for c in chunk_document("lend", POLICY, max_words=17, overlap=2) if c["heading"].endswith("Limits")]
    assert len(tight) == 2


def test_tables_stay_whole():
    chunks = chunk_document("lend", POLICY, max_words=6, overlap=1)
    tables = [c for c in chunks if c["text"].startswith("|")]
    assert len(tables) == 1
    assert tables[0]["text"].count("\n") == 3 and tables[0]["heading"] == "Lending policy > Exclusions"


def test_long_blocks_are_windowed_and_sections_never_mix():
    long = "# A\n" + " ".join(f"x{i}" for i in range(25)) + "\n# B\nshort text"
    chunks = chunk_document("d", long, max_words=10, overlap=2)
    a = [c for c in chunks if c["heading"] == "A"]
    assert [len(c["text"].split()) for c in a] == [10, 10, 9]
    assert chunks[-1]["heading"] == "B" and chunks[-1]["text"] == "short text"
    for c in chunks:
        if not c["text"].startswith("|"):
            assert len(c["text"].split()) <= 10
