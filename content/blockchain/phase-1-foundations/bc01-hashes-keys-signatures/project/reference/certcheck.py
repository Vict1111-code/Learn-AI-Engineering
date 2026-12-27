"""The same tool in Python, for the checks of this repository. Learners are asked to write it in Go."""
import hashlib
import json
import os
import re
import sys
from datetime import date

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey


def record(c):
    if not (re.fullmatch(r"[A-Za-z0-9-]{1,40}", c["id"]) and re.fullmatch(r"[0-9a-f]{64}", c["sha256"]) and re.fullmatch(r"\d{4}-\d\d-\d\d", c["issued"])):
        raise ValueError("the ID, the date or the fingerprint has the wrong form")
    if any(not t or t != t.strip() or not t.isprintable() for t in (c["name"], c["course"])):
        raise ValueError("the name and the course must be one line of ordinary text")
    date.fromisoformat(c["issued"])
    return "\n".join(["certificate-v1", c["id"], c["name"], c["course"], c["issued"], c["sha256"], ""]).encode()


def hash_file(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def keygen(path):
    private = Ed25519PrivateKey.generate()
    try:
        handle = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        sys.exit(f"{path} already exists. A key is never overwritten.")
    with os.fdopen(handle, "w") as f:
        f.write(private.private_bytes_raw().hex() + "\n")
    print(private.public_key().public_bytes_raw().hex())


def sign(key_path, pdf, cert_id, name, course, issued):
    private = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(open(key_path).read().strip()))
    c = {"id": cert_id, "name": name, "course": course, "issued": issued, "sha256": hash_file(pdf)}
    signature = private.sign(record(c)).hex()
    with open(pdf + ".sig.json", "w", encoding="utf-8") as f:
        json.dump({**c, "key": private.public_key().public_bytes_raw().hex(), "signature": signature}, f, indent=2)
    print("Signed:", pdf + ".sig.json")


def signature_ok(c):
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(c["key"])).verify(bytes.fromhex(c["signature"]), record(c))
        return True
    except (InvalidSignature, ValueError):
        return False


def decide(c, pdf_hash, r):
    key = next((k for k in r["keys"] if k["key"] == c["key"]), None)
    if key is None:
        return "UNKNOWN SIGNER"
    if not signature_ok(c):
        return "EDITED"
    if c["sha256"] != pdf_hash:
        return "EDITED"
    if c["id"] in r["cancelled"]:
        return "CANCELLED"
    if key["status"] == "stolen" and r["issued"].get(c["id"]) != c["sha256"]:
        return "UNKNOWN SIGNER"
    if c["issued"] < key["from"] or (key["until"] and c["issued"] > key["until"]):
        return "UNKNOWN SIGNER"
    return "GENUINE"


def verify(pdf, sig, registry):
    c = json.load(open(sig, encoding="utf-8"))
    word = decide(c, hash_file(pdf), json.load(open(registry, encoding="utf-8")))
    print(word)
    print(f"Given to {c['name']} for {c['course']} on {c['issued']}." if word == "GENUINE" else "Do not accept it. Ask the academy.")
    sys.exit(word != "GENUINE")


if __name__ == "__main__":
    commands = {"keygen": (keygen, 1), "sign": (sign, 6), "verify": (verify, 3)}
    name, rest = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if name not in commands or len(rest) != commands[name][1]:
        sys.exit("How to use it: certcheck keygen KEYFILE | sign KEYFILE PDF ID NAME COURSE DATE | verify PDF SIGFILE REGISTRY")
    try:
        commands[name][0](*rest)
    except (OSError, ValueError, KeyError) as e:
        sys.exit(f"I cannot do that: {type(e).__name__}. Check the file names.")
