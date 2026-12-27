"""A minimal golden dataset that passes dataset_check.py, to show the format. Not a model answer for the project:
its 'expected' fields are copied from the current policy without any error analysis.

Usage: python build_golden.py   (in a folder with make_logs.py and kora_logs/)
"""
import hashlib
import json
import random
import re
from pathlib import Path

from make_logs import build

traces, examples, _, _ = build()
rng = random.Random(0)
clean = []
seen = set()
for t in traces:
    q = re.sub(r"^Hi, I'm [A-Za-z ]+, phone 0\d{10}\. ", "", t["question"])
    key = re.sub(r"[^a-z0-9]+", " ", q.lower()).strip()
    if key in seen or any(key == re.sub(r"[^a-z0-9]+", " ", e["q"].lower()).strip() for e in examples):
        continue
    seen.add(key)
    clean.append({"id": t["id"], "input": q, "expected": "per current policy", "source": "log",
                  "slices": {"topic": t["topic"], "language": t["language"], "channel": t["channel"]},
                  "depends_on": t["retrieved"]})
# split by question family, so paraphrases and the same template with other ids never straddle dev and test
def family(c):
    return re.sub(r"\b(o \d+|\d+|lagos|abuja|enugu|kano|kettle|chair|blender|standing fan|lamp)\b", "",
                  re.sub(r"[^a-z0-9]+", " ", c["input"].lower())).split()[:4].__str__()
groups = {}
for c in clean:
    groups.setdefault(family(c), []).append(c)
names = sorted(groups)
rng.shuffle(names)
test, dev = [], []
for i, n in enumerate(names):
    (dev if i % 4 == 0 else test).extend(groups[n])
for i, topic in enumerate(["warranty", "installation", "promo", "stores", "loyalty"] * 3):
    dev.append({"id": f"sy{i + 1:02d}", "input": f"Synthetic {topic} question number {i + 1} about case {i * 7 + 3}",
                "expected": "per current policy", "source": "synthetic", "slices": {"topic": topic, "language": "en"},
                "depends_on": []})
for i in range(12):
    test.append({"id": f"ex{i + 1:02d}", "input": f"Expert case {i + 1}: refund for a clearance item bought on day {i + 2}",
                 "expected": "clearance items cannot be returned", "source": "expert",
                 "slices": {"topic": "returns", "language": "en"}, "depends_on": ["D01"]})
g = Path("golden")
g.mkdir(exist_ok=True)
for name, rows in (("dev.jsonl", dev), ("test.jsonl", test)):
    (g / name).write_text("\n".join(json.dumps(r) for r in rows) + "\n")
files = {n: hashlib.sha256((g / n).read_bytes()).hexdigest() for n in ("dev.jsonl", "test.jsonl")}
(g / "MANIFEST.json").write_text(json.dumps({"version": "2026-12-31.1", "files": files}, indent=1))
labels = ["correct"] * 40 + ["wrong"] * 10
other = labels[:]
other[0], other[45] = "wrong", "correct"
Path("agreement.json").write_text(json.dumps({"ids": [c["id"] for c in test[:50]], "a": labels, "b": other}))
for f in ("GUIDELINES.md", "ERROR_ANALYSIS.md", "REPORT.md"):
    Path(f).write_text("x\n")
print(f"dev {len(dev)}, test {len(test)}")
