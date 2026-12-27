#!/usr/bin/env python3
"""Blockchain, module 3 project: the references must pass self_check.py, and known mistakes must fail the right checks.

Usage: python scripts/verify_paywatch_project.py      (needs git; also checks the Go reference if go is installed)
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "content/blockchain/phase-2-ethereum-solidity/bc03-talking-to-ethereum/project"
CODE = (P / "reference/paywatch.py").read_text(encoding="utf-8")
CASES = {   # name: (text to replace, replacement, words that must appear in the failed checks; None: must pass)
    "reference": ("", "", None),
    "any network is fine": ('    if number(node.call("eth_chainId")) != MAINNET:\n        raise NodeError("this node is not on Ethereum mainnet")\n', "", "not on Ethereum mainnet"),
    "18 decimals for every token": ('    decimals = number(node.call("eth_call", {"to": USDC, "data": DECIMALS}, "latest"))\n', "    decimals = 18\n", "one payment of 25 USDC"),
    "latest counts as final": ('    final = node.call("eth_getBlockByNumber", "finalized", False)\n', '    final = node.call("eth_getBlockByNumber", "latest", False)\n', "a block of the last few minutes"),
    "safe counts as final": ('"finalized", False)', '"safe", False)', "one block after the last final one"),
    "one query for the whole range": ("        stop = min(start + MAX_RANGE - 1, end)\n", "        stop = end\n", "--json prints one JSON object"),
    "the last block of each range is lost": ("        start = stop + 1\n", "        start = stop + 2\n", "two payments"),
    "every token is USDC": ([('"address": USDC,\n', "\n"), ('log["address"].lower() != USDC or ', "")], None, "only calls itself USDC"),
    "old payments count": ('o["created_block"], head)', 'max(o["created_block"] - 1000, 0), head)', "from before the order"),
    "the block hash is not checked": ("            if hash_at(n) != log[\"blockHash\"].lower():\n                continue", "            if False:\n                continue", "no longer has"),
    "the final block is not final": ("            if n <= finalized:", "            if n < finalized:", "exactly in the last final block"),
    "overpayment is not refunded": ('"refund": str(max(sure - want, 0)) if status == "ship" else "0"', '"refund": "0"', "10.75 USDC"),
    "a part payment is shipped": ('        elif sure + unsure > 0:\n            status = "underpaid"\n', "        elif sure + unsure > 0:\n            status = \"ship\"\n", "20 USDC for an order of 30"),
    "no patience with a busy node": ("                if e.code == 429 and attempt < 4:", "                if False:", "HTTP 429"),
    "amounts as floats": ("    units = d * 10**decimals\n", "    units = Decimal(int(float(d) * 10**decimals))\n", "smaller than the token can pay"),
    "crash on a missing file": ("    except (OSError, ValueError, KeyError, TypeError) as e:\n        print(f\"I could not read", "    except (ValueError,) as e:\n        print(f\"I could not read", "does not exist"),
}


def run(code, commits=8):
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for f in (P / "files").iterdir():
            if f.is_file():
                shutil.copy(f, t)
        if code is None:
            for f in ("go.mod", "main.go"):
                shutil.copy(P / "reference" / f, t)
        else:
            (t / "paywatch.py").write_text(code, encoding="utf-8")
        (t / "runbook.md").write_text("x")
        (t / "test_paywatch.py").write_text("\n".join(f"def test_{i}(): pass" for i in range(10)))
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run([*git, "init", "-q"], cwd=t, check=True)
        for i in range(commits):
            (t / "README.md").write_text(f"How to use it {i}. What ship means. What it does not check.")
            subprocess.run([*git, "add", "README.md"], cwd=t, check=True)
            subprocess.run([*git, "commit", "-qm", f"Step {i}"], cwd=t, check=True)
        r = subprocess.run([sys.executable, "self_check.py"], cwd=t, capture_output=True, text=True, timeout=900)
        lines = r.stdout.split("\n") + [""]
        return [line + " " + lines[i + 1].strip() for i, line in enumerate(lines[:-1]) if line.startswith("FAIL")], r.stdout


bad = 0
for name, (old, new, words) in CASES.items():
    code = CODE
    for o, n in (old if isinstance(old, list) else [(old, new)]):
        assert o in code, f"{name}: the text to replace is not in the reference"
        code = code.replace(o, n, 1)
    failed, out = run(code)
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
