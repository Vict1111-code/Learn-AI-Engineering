"""Writes ../files/test_data.json. The keys come from fixed sentences, so they are public and protect nothing."""
import hashlib
import json
from pathlib import Path

from certcheck import decide, record
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ACADEMY = "Benue Skills Academy"


def key(name):
    return Ed25519PrivateKey.from_private_bytes(hashlib.sha256(f"test key, protects nothing: {name}".encode()).digest())


def public(k):
    return k.public_key().public_bytes_raw().hex()


def pdf(name, course, grade, date):
    text = f"BT /F1 18 Tf 60 740 Td ({ACADEMY}) Tj 0 -40 Td ({name}) Tj 0 -40 Td ({course}) Tj 0 -40 Td (Grade {grade}, {date}) Tj ET"
    return ("%PDF-1.4\n1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n"
            "3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >> endobj\n"
            f"4 0 obj << /Length {len(text)} >> stream\n{text}\nendstream endobj\n5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\ntrailer << /Root 1 0 R >>\n%%EOF\n")


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def sign(k, text, cert_id, name, course, issued):
    c = {"id": cert_id, "name": name, "course": course, "issued": issued, "sha256": sha(text)}
    return {**c, "key": public(k), "signature": k.sign(record(c)).hex()}


def seal(*parts):
    return sha("|".join(("bc01", *parts)))[:20]


old, lost, now, stranger = key("2024"), key("2025"), key("2026"), key("somebody else")
FILES = {
    "ada.pdf": pdf("Ada Obi", "Web development", "B", "2026-07-31"),
    "ada-new-grade.pdf": pdf("Ada Obi", "Web development", "A", "2026-07-31"),
    "musa.pdf": pdf("Musa Bello", "Data analysis", "C", "2026-07-31"),
    "ene.pdf": pdf("Ene Agada", "Networking", "B", "2024-12-31"),
    "terna.pdf": pdf("Terna Iorfa", "Networking", "A", "2025-03-14"),
    "late.pdf": pdf("Sam Late", "Networking", "A", "2025-02-10"),
    "stolen.pdf": pdf("Rich Buyer", "Web development", "A", "2025-05-20"),
}
ada = sign(now, FILES["ada.pdf"], "BSA-2026-0114", "Ada Obi", "Web development", "2026-07-31")
musa = sign(now, FILES["musa.pdf"], "BSA-2026-0115", "Musa Bello", "Data analysis", "2026-07-31")
ene = sign(old, FILES["ene.pdf"], "BSA-2024-0009", "Ene Agada", "Networking", "2024-12-31")
terna = sign(lost, FILES["terna.pdf"], "BSA-2025-0031", "Terna Iorfa", "Networking", "2025-03-14")
fake = sign(stranger, FILES["stolen.pdf"], "BSA-2026-0200", "Rich Buyer", "Web development", "2026-07-31")
SIGS = {
    "ada": ada,
    "ada-date": {**ada, "issued": "2026-07-30"},
    "ada-name": {**ada, "name": "Ada Obl"},
    "ada-id": {**ada, "id": "BSA-2026-0113"},
    "ada-signature": {**ada, "signature": ("0" if ada["signature"][0] != "0" else "1") + ada["signature"][1:]},
    "ada-short": {**ada, "signature": ada["signature"][:-2]},
    "ada-not-hex": {**ada, "signature": "GENUINE"},
    "ada-other-key": {**ada, "key": public(old)},
    "ada-other-hash": {**ada, "sha256": sha(FILES["ada-new-grade.pdf"])},
    "musa": musa,
    "musa-date": {**musa, "issued": "2026-08-01"},
    "ene": ene,
    "after-the-end": sign(old, FILES["late.pdf"], "BSA-2025-0011", "Sam Late", "Networking", "2025-02-10"),
    "before-the-start": sign(now, FILES["terna.pdf"], "BSA-2025-0031", "Terna Iorfa", "Networking", "2025-03-14"),
    "terna": terna,
    "thief-new-id": sign(lost, FILES["stolen.pdf"], "BSA-2025-0077", "Rich Buyer", "Web development", "2025-05-20"),
    "thief-old-id": sign(lost, FILES["stolen.pdf"], "BSA-2025-0031", "Rich Buyer", "Web development", "2025-05-20"),
    "stranger": fake,
    "stranger-says-academy-key": {**fake, "key": public(now)},
}
REGISTRY = {
    "academy": ACADEMY,
    "keys": [
        {"key": public(old), "from": "2024-01-01", "until": "2024-12-31", "status": "ended"},
        {"key": public(lost), "from": "2025-01-01", "until": "2025-06-30", "status": "stolen"},
        {"key": public(now), "from": "2025-07-01", "until": "", "status": "active"},
    ],
    "issued": {c["id"]: c["sha256"] for c in (ene, terna, ada, musa)},
    "cancelled": ["BSA-2026-0115"],
}
CASES = [
    ("ada.pdf", "ada", "an ordinary certificate of this year"),
    ("ada-new-grade.pdf", "ada", "the PDF has another grade, the signature file is the real one"),
    ("ada-new-grade.pdf", "ada-other-hash", "the PDF was changed, and the fingerprint in the signature file was changed to fit"),
    ("ada.pdf", "ada-date", "one day was changed in the signature file"),
    ("ada.pdf", "ada-name", "one letter of the name was changed in the signature file"),
    ("ada.pdf", "ada-id", "the ID in the signature file was changed"),
    ("ada.pdf", "ada-signature", "one character of the signature was changed"),
    ("ada.pdf", "ada-short", "the signature is one byte too short"),
    ("ada.pdf", "ada-not-hex", "the signature is a word, not hex"),
    ("ada.pdf", "ada-other-key", "the signature file names another key of the academy"),
    ("musa.pdf", "ada", "the signature file of another student"),
    ("musa.pdf", "musa", "the academy has cancelled this ID"),
    ("musa.pdf", "musa-date", "the ID is cancelled, and the date was changed too"),
    ("ene.pdf", "ene", "signed on the last day of a key that has ended"),
    ("late.pdf", "after-the-end", "dated six weeks after its key had ended"),
    ("terna.pdf", "before-the-start", "dated before its key existed"),
    ("terna.pdf", "terna", "signed with the stolen key, and it is on the public list"),
    ("stolen.pdf", "thief-new-id", "signed with the stolen key, and its ID is not on the public list"),
    ("stolen.pdf", "thief-old-id", "signed with the stolen key, and it uses the ID of an honest student"),
    ("stolen.pdf", "stranger", "a valid signature from a key that is not on the list"),
    ("stolen.pdf", "stranger-says-academy-key", "signed by a stranger, who writes the academy's key into the file"),
]
SIGN = [("ada.pdf", "BSA-2026-0114", "Ada Obi", "Web development", "2026-07-31"),
        ("musa.pdf", "BSA-2026-0301", "Ọlámidé Ògúnlànà", "Data & AI, part 1", "2026-02-28")]
data = {
    "note": "Everything here is invented. The keys protect nothing.",
    "seed": now.private_bytes_raw().hex(),
    "public": public(now),
    "files": FILES,
    "signature_files": SIGS,
    "registry": REGISTRY,
    "cases": [{"pdf": p, "signature_file": s, "what": w, "sealed": seal(p, s, decide(SIGS[s], sha(FILES[p]), REGISTRY))} for p, s, w in CASES],
    "sign": [{"arguments": a, "sealed": seal(*a, sign(now, FILES[a[0]], *a[1:])["signature"])} for a in SIGN],
}
(Path(__file__).parent.parent / "files/test_data.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print([(w, decide(SIGS[s], sha(FILES[p]), REGISTRY)) for p, s, w in CASES])
