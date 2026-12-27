#!/usr/bin/env python3
"""Blockchain, module 2 project: the references must pass self_check.py, and known mistakes must fail the right checks.

Usage: python scripts/verify_chaincheck_project.py      (needs git and cryptography; also checks the Go reference if go is installed)
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "content/blockchain/phase-1-foundations/bc02-blocks-mining-bitcoin/project"
CODE = (P / "reference/chaincheck.py").read_text(encoding="utf-8")
CASES = {   # name: (text to replace, replacement, words that must appear in the failed checks; None: must pass)
    "reference": ("", "", None),
    "work is never checked": ('        if int.from_bytes(h["hash"], "little") > target:\n            rejected[name] = "bad-pow"\n            continue\n', "", "never brought under its target"),
    "any target is allowed": ("if target is None or target > limit:", "if target is None:", "easier target than the network allows"),
    "the most blocks win": ('max(blocks, key=lambda n: blocks[n]["work"])', 'max(blocks, key=lambda n: blocks[n]["height"])', "the tip of the best chain"),
    "the last of equals wins": ('max(blocks, key=lambda n: blocks[n]["work"])', 'max(reversed(list(blocks)), key=lambda n: blocks[n]["work"])', "the tip of the best chain"),
    "time must beat the parent": ('if times and h["time"] <= sorted(times)[len(times) // 2]:', 'if times and h["time"] <= times[-1]:', "5 minutes before"),
    "equal to the median is fine": ('h["time"] <= sorted(times)[len(times) // 2]', 'h["time"] < sorted(times)[len(times) // 2]', "exactly the middle"),
    "no clock": ('        if h["time"] > now + params["max_future"]:\n            rejected[name] = "too-new"\n            continue\n', "", "too far in the future"),
    "future blocks refused forever": ('rejected[name] = "too-new"', 'rejected[name] = "bad-time"', "too far in the future"),
    "merkle without signatures": ("merkle_root([wtxid(t) for t in txs])", "merkle_root([txid(t) for t in txs])", "block 6"),
    "odd levels not doubled": ("            level.append(level[-1])\n", "            level = level + [bytes(32)]\n", "two transactions that spend one coin"),
    "no double spend inside a block": ("            if point in spent:\n                return \"double-spend\"\n", "", "two transactions that spend one coin"),
    "maturity off by one": ('height - coin["height"] < params["maturity"]', 'height - coin["height"] <= params["maturity"]', "block 6"),
    "no maturity": ('            if coin["coinbase"] and height - coin["height"] < params["maturity"]:\n                return "immature-coinbase"\n', "", "reward of block 10 at height 13"),
    "halving one block late": ('params["subsidy"] >> (height // params["halving"])', 'params["subsidy"] >> (max(height - 1, 0) // params["halving"])', "keeps the reward of the old era"),
    "fees are lost": ("    if sum(o[\"value\"] for o in txs[0][\"outputs\"]) > subsidy + fees:", "    if sum(o[\"value\"] for o in txs[0][\"outputs\"]) > subsidy:", "keeps the fee"),
    "owner never checked": ('            if address(i["key"]) != coin["to"]:\n                return "wrong-owner"\n', "", "with his own key"),
    "signature never checked": ('            if not signature_ok(i["key"], i["sig"], message):\n                return "bad-signature"\n', "", "a signature for another transaction"),
    "overspend allowed": ('            if total_out > total_in:\n                return "overspend"\n', "", "10,000 more than it has"),
    "zero is an amount": ('o["value"] <= 0', 'o["value"] < 0', "an output of zero"),
    "children of bad blocks accepted": ('        elif parent_name in rejected:\n            rejected[name] = "bad-parent"\n            continue\n', "", "builds on a block without work"),
    "tip has no confirmation": ('result["height"] - height + 1', 'result["height"] - height', "the right confirmations"),
    "only the best chain is searched": ('    for b in chain["blocks"]:\n        for tx in b.get("txs") or []:\n            for k, o', '    for b in [{"txs": t} for _, t in result["path"]]:\n        for tx in b.get("txs") or []:\n            for k, o', "outputs pay the desk"),
    "crash on a missing file": ("except (OSError, ValueError, KeyError, TypeError, AttributeError) as e", "except (ValueError, KeyError) as e", "a file that does not exist"),
    "credits after zero blocks": ("        if needed < 1:\n            raise ValueError\n", "", "zero confirmations"),
}


def run(code: str | None, commits: int = 8) -> tuple[list[str], str]:
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for f in (P / "files").iterdir():
            shutil.copy(f, t)
        if code is None:
            for f in ("go.mod", "main.go"):
                shutil.copy(P / "reference" / f, t)
        else:
            (t / "chaincheck.py").write_text(code, encoding="utf-8")
        (t / "deposit-policy.md").write_text("x")
        (t / "test_chaincheck.py").write_text("\n".join(f"def test_{i}(): pass" for i in range(12)))
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run([*git, "init", "-q"], cwd=t, check=True)
        for i in range(commits):
            (t / "README.md").write_text(f"How to use it {i}. What a credit means. What it does not check.")
            subprocess.run([*git, "add", "README.md"], cwd=t, check=True)
            subprocess.run([*git, "commit", "-qm", f"Step {i}"], cwd=t, check=True)
        r = subprocess.run([sys.executable, "self_check.py"], cwd=t, capture_output=True, text=True, timeout=900)
        failed = [line for line in r.stdout.split("\n") if line.startswith("FAIL")]
        return failed, r.stdout


bad = 0
for name, (old, new, words) in CASES.items():
    assert old in CODE, f"{name}: the text to replace is not in the reference"
    failed, out = run(CODE.replace(old, new, 1))
    ok = not failed if words is None else any(words in line for line in failed)
    bad += not ok
    print(("ok  " if ok else "BAD ") + f"{name}: {[f[6:60] for f in failed][:4]}" + ("" if ok else "\n" + out[-3000:]))
failed, out = run(CODE, commits=3)
ok = any("at least 8 commits" in f for f in failed)
bad += not ok
print(("ok  " if ok else "BAD ") + "too few commits")
if shutil.which("go"):
    failed, out = run(None)
    bad += bool(failed)
    print(("ok  " if not failed else "BAD ") + f"the reference in Go: {failed}" + ("" if not failed else "\n" + out[-3000:]))
    r = subprocess.run(["go", "vet", "."], cwd=P / "reference", capture_output=True, text=True)
    bad += r.returncode != 0
    print(("ok  " if r.returncode == 0 else "BAD ") + "go vet" + ("" if r.returncode == 0 else "\n" + r.stderr))
sys.exit(bool(bad))
