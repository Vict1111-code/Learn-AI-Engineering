import hashlib

from solution import diff, fingerprint, row_hash, summary

F = ["id", "text", "team"]
OLD = [{"id": "t1", "text": "card charged twice", "team": "billing"},
       {"id": "t2", "text": "parcel late", "team": "delivery"},
       {"id": "t3", "text": "kettle lid cracked", "team": "returns"}]


def test_row_hash():
    assert row_hash(OLD[0], F) == hashlib.sha256(b'["t1", "card charged twice", "billing"]').hexdigest()
    assert row_hash({**OLD[0], "agent": "ada"}, F) == row_hash(OLD[0], F)     # fields not hashed do not matter


def test_fingerprint_order_independent():
    assert fingerprint(OLD, F) == fingerprint(list(reversed(OLD)), F)
    assert fingerprint(OLD, F) != fingerprint(OLD[:2], F)
    assert fingerprint([], F) == hashlib.sha256(b"").hexdigest()
    relabelled = [OLD[0], OLD[1], {**OLD[2], "team": "technical"}]
    assert fingerprint(OLD, F) != fingerprint(relabelled, F)


def test_diff_and_summary():
    new = [OLD[1], {**OLD[2], "team": "technical"}, {"id": "t4", "text": "app wont pair", "team": "technical"}]
    assert diff(OLD, new, "id", F) == {"added": ["t4"], "removed": ["t1"], "changed": ["t3"]}
    assert summary(OLD, new, "id", F) == "+1 -1 ~1, same fingerprint: no"
    assert summary(OLD, list(reversed(OLD)), "id", F) == "+0 -0 ~0, same fingerprint: yes"
