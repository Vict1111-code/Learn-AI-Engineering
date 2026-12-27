"""Check your golden dataset folder for the Module 5.1 project before you submit.

Usage: python dataset_check.py [project_dir]   (default: the current folder; needs kora_logs/ from make_logs.py)

Expects:
  golden/dev.jsonl, golden/test.jsonl   one case per line: {"id", "input", "expected", "slices": {"topic", "language", ...},
                                        "source": "log" | "expert" | "synthetic", "depends_on": [document ids]}
  golden/MANIFEST.json                  {"version": "...", "files": {"dev.jsonl": "<sha256>", "test.jsonl": "<sha256>"}}
  GUIDELINES.md, ERROR_ANALYSIS.md, REPORT.md
  agreement.json                        {"ids": [...], "a": [...labels], "b": [...labels]} for at least 50 cases

It checks sizes, unique ids, required fields, slices, personal data, near duplicates between dev and test, leaks from the
prompt's few-shot examples, the manifest hashes and labeller agreement. Exit code 0 means every check passed.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

PHONE = re.compile(r"\b0[789][01]\d{8}\b")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
NAMES = ["Ada Obi", "Bola Ade", "Chidi Eze", "Dami Ola", "Efe Uche"]
problems = []


def check(ok, msg):
    print(("PASS  " if ok else "FAIL  ") + msg)
    if not ok:
        problems.append(msg)


def words(text):
    text = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", text.lower())
    w = re.sub(r"[^a-z0-9]+", " ", text).split()
    return {tuple(w[i:i + 3]) for i in range(max(1, len(w) - 2))} if w else set()


def jaccard(a, b):
    x, y = words(a), words(b)
    return len(x & y) / len(x | y) if x | y else 0.0


def load(path):
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                check(False, f"{path.name} line {n} is not valid JSON")
    return rows


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in set(a) | set(b))
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def main(root="."):
    root = Path(root)
    g = root / "golden"
    for f in ["golden/dev.jsonl", "golden/test.jsonl", "golden/MANIFEST.json", "GUIDELINES.md", "ERROR_ANALYSIS.md",
              "REPORT.md", "agreement.json"]:
        check((root / f).exists(), f"{f} exists")
    if problems:
        return finish()
    dev, test = load(g / "dev.jsonl"), load(g / "test.jsonl")
    check(len(dev) >= 40, f"dev has at least 40 cases ({len(dev)})")
    check(len(test) >= 100, f"test has at least 100 cases ({len(test)})")
    ids = [c.get("id") for c in dev + test]
    check(len(ids) == len(set(ids)) and None not in ids, "every case has a unique id across dev and test")
    need = {"id", "input", "expected", "slices", "source", "depends_on"}
    bad = [c.get("id") for c in dev + test if not need <= set(c)]
    check(not bad, f"every case has {sorted(need)} (missing in {bad[:5]})")
    bad_src = [c.get("id") for c in dev + test if c.get("source") not in ("log", "expert", "synthetic")]
    check(not bad_src, f"source is log, expert or synthetic (wrong in {bad_src[:5]})")
    no_slices = [c.get("id") for c in dev + test if not {"topic", "language"} <= set(c.get("slices") or {})]
    check(not no_slices, f"every case has topic and language slices (missing in {no_slices[:5]})")
    pcm = sum((c.get("slices") or {}).get("language") == "pcm" for c in test)
    check(pcm >= 15, f"test has at least 15 Pidgin cases ({pcm})")
    experts = sum(c.get("source") == "expert" for c in test)
    check(experts >= 10, f"test has at least 10 expert-written hard cases ({experts})")
    pii = [c["id"] for c in dev + test if PHONE.search(str(c.get("input"))) or EMAIL.search(str(c.get("input")))
           or any(n in str(c.get("input")) for n in NAMES)]
    check(not pii, f"no phone numbers, emails or customer names in inputs (found in {pii[:5]})")
    dups = [(t["id"], d["id"]) for t in test for d in dev if jaccard(str(t["input"]), str(d["input"])) >= 0.8]
    check(not dups, f"no test case is a near copy of a dev case ({len(dups)} pairs, e.g. {dups[:3]})")
    ex_path = root / "kora_logs" / "prompt_examples.json"
    if ex_path.exists():
        examples = json.loads(ex_path.read_text())
        leaks = [t["id"] for t in test if any(jaccard(str(t["input"]), e["q"]) >= 0.8 for e in examples)]
        check(not leaks, f"no test case leaks from the prompt's few-shot examples (found {leaks[:5]})")
    else:
        check(False, "kora_logs/prompt_examples.json exists (run make_logs.py)")
    manifest = json.loads((g / "MANIFEST.json").read_text())
    for name in ("dev.jsonl", "test.jsonl"):
        digest = hashlib.sha256((g / name).read_bytes()).hexdigest()
        check(manifest.get("files", {}).get(name) == digest, f"MANIFEST.json hash matches {name}")
    check(bool(manifest.get("version")), "MANIFEST.json has a version")
    agree = json.loads((root / "agreement.json").read_text())
    a, b = agree.get("a", []), agree.get("b", [])
    if check(len(a) == len(b) >= 50, f"agreement.json has two label lists of at least 50 ({len(a)}, {len(b)})"):
        k = kappa(a, b)
        check(k >= 0.6, f"labeller agreement kappa is at least 0.6 ({k:.2f})")
    return finish()


def finish():
    print(f"\n{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]))
