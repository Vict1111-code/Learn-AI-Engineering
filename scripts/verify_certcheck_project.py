#!/usr/bin/env python3
"""Blockchain, module 1 project: the references must pass self_check.py, and known mistakes must fail the right checks.

Usage: python scripts/verify_certcheck_project.py      (needs git and cryptography; also checks the Go reference if go is installed)
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "content/blockchain/phase-1-foundations/bc01-hashes-keys-signatures/project"
CODE = (P / "reference/certcheck.py").read_text(encoding="utf-8")
CASES = {   # name: (text to replace, replacement, words that must appear in the failed checks; None: must pass)
    "reference": ("", "", None),
    "the PDF is never hashed": ('    if c["sha256"] != pdf_hash:\n        return "EDITED"\n', "", "the PDF has another grade"),
    "the signature is never checked": ('    if not signature_ok(c):\n        return "EDITED"\n', "", "one character of the signature"),
    "trusts the key in the file": ('    if key is None:\n        return "UNKNOWN SIGNER"\n', '    key = key or {"status": "active", "from": "", "until": ""}\n', "a key that is not on the list"),
    "cancelled before edited": ('    if not signature_ok(c):\n', '    if c["id"] in r["cancelled"]:\n        return "CANCELLED"\n    if not signature_ok(c):\n', "the date was changed too"),
    "last day is too late": ('c["issued"] > key["until"]', 'c["issued"] >= key["until"]', "the last day of a key"),
    "dates of the key ignored": ('if c["issued"] < key["from"] or (key["until"] and c["issued"] > key["until"]):', "if False:", "before its key existed"),
    "stolen key refuses everybody": ('and r["issued"].get(c["id"]) != c["sha256"]', "", "it is on the public list"),
    "stolen key treated as ended": ('key["status"] == "stolen"', 'key["status"] == "robbed"', "its ID is not on the public list"),
    "only the ID is looked up": ('r["issued"].get(c["id"]) != c["sha256"]', 'c["id"] not in r["issued"]', "the ID of an honest student"),
    "fields without separators": ('"\\n".join(["certificate-v1"', '"".join(["certificate-v1"', "sign ada.pdf"),
    "last line break forgotten": ('c["sha256"], ""])', 'c["sha256"]])', "sign ada.pdf"),
    "not UTF-8": ('c["sha256"], ""]).encode()', 'c["sha256"], ""]).encode("utf-16")', "sign ada.pdf"),
    "key overwritten": ("os.O_CREAT | os.O_EXCL", "os.O_CREAT | os.O_TRUNC", "a second keygen refuses"),
    "key readable by everybody": ("0o600", "0o644", "nobody else on this computer"),
    "private key printed": ('    print(private.public_key().public_bytes_raw().hex())\n', '    print(private.public_key().public_bytes_raw().hex(), private.private_bytes_raw().hex())\n', "never shown"),
    "the same key every time": ("Ed25519PrivateKey.generate()", 'Ed25519PrivateKey.from_private_bytes(b"1" * 32)', "a second key is different"),
    "crash on a missing file": ("except (OSError, ValueError, KeyError) as e", "except KeyError as e", "a PDF that does not exist"),
    "any name is accepted": ("if any(not t or", "if False and any(not t or", "a name with a line break"),
    "always exit code 0": ('    sys.exit(word != "GENUINE")', "", "the PDF has another grade"),
}


def run(name: str, code: str, commits: int = 8, key_in_history: bool = False, go: bool = False) -> tuple[list[str], str]:
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for f in (P / "files").iterdir():
            shutil.copy(f, t)
        if go:
            for f in ("go.mod", "main.go", "main_test.go"):
                shutil.copy(P / "reference" / f, t)
        else:
            (t / "certcheck.py").write_text(code, encoding="utf-8")
        (t / ".gitignore").write_text("*.key\n")
        (t / "key-plan.md").write_text("x")
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run([*git, "init", "-q"], cwd=t, check=True)
        for i in range(commits):
            (t / "README.md").write_text(f"What it proves {i}. What it does not prove.")
            if key_in_history and i == 2:
                (t / "old.key").write_text("x")
                subprocess.run([*git, "add", "-f", "old.key"], cwd=t, check=True)
            if key_in_history and i == 3:
                subprocess.run([*git, "rm", "-qf", "old.key"], cwd=t, check=True)
            subprocess.run([*git, "add", "README.md"], cwd=t, check=True)
            subprocess.run([*git, "commit", "-qm", f"Step {i}"], cwd=t, check=True)
        r = subprocess.run([sys.executable, "self_check.py"], cwd=t, capture_output=True, text=True, timeout=400)
        failed = [ln[6:] for ln in r.stdout.splitlines() if ln.startswith("FAIL")]
        assert (r.returncode == 0) == (not failed) and (t / "self_check.txt").exists(), r.stdout + r.stderr
        return failed, r.stdout + r.stderr


bad = 0


def result(name: str, ok: bool, failed: list[str], out: str) -> None:
    global bad
    bad += not ok
    print(("ok  " if ok else "BAD ") + f"{name}: {failed}" + ("" if ok else "\n" + out))


for name, (old, new, want) in CASES.items():
    assert not old or CODE.count(old) == 1, name
    failed, out = run(name, CODE.replace(old, new) if old else CODE)
    result(name, not failed if want is None else any(want in f for f in failed), failed, out)
failed, out = run("three commits", CODE, commits=3)
result("three commits only", len(failed) == 1 and "8 commits" in failed[0], failed, out)
failed, out = run("key in history", CODE, key_in_history=True)
result("a key in an old commit", len(failed) == 1 and "old commit" in failed[0], failed, out)
if shutil.which("go"):
    failed, out = run("Go reference", CODE, go=True)
    result("the reference in Go", not failed, failed, out)
    tests = subprocess.run(["go", "test", "./..."], cwd=P / "reference", capture_output=True, text=True)
    result("the tests of the reference in Go", tests.returncode == 0, [], tests.stdout + tests.stderr)
else:
    print("skip  the reference in Go: go is not installed")
sys.exit(bool(bad))
