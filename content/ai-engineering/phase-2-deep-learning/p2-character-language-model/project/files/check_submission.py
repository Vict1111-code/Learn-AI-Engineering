"""Run this in your project folder before you submit. It needs data.py beside it and takes a few minutes on a CPU.

    python check_submission.py

It expects:
  lm.py       with load_model(path) -> a torch module in evaluation mode. model(x) takes token numbers (B, T) with
              T from 1 to 64 and returns logits (B, T, 65). Position t may use x[:, :t+1] and nothing later.
  train.py    python train.py --model transformer --steps 20 --seed 0 --out some/file.pt
              (also --model bigram and --model mlp). On the CPU, the same command must give the same weights.
  sample.py   python sample.py --checkpoint FILE --prompt "ROMEO:" --n 200 --temperature 0.8 --seed 1
              prints the prompt and n new characters, and nothing else.
  checkpoints/bigram.pt, checkpoints/mlp.pt, checkpoints/transformer.pt

Results are printed and saved to check_report.json. Commit that file. Do not edit this script.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import torch
import torch.nn.functional as F

from data import CHARS, load

LIMITS = {"bigram": 2.52, "mlp": 1.90, "transformer": 1.72}      # highest allowed loss on the test text
TOO_GOOD = 1.30
FILES = ["README.md", "requirements.txt", "report.md", "samples.md", "runs.jsonl", "lm.py", "train.py", "sample.py"]
results = []


def check(name, ok, detail=""):
    results.append({"check": name, "passed": bool(ok), "detail": str(detail)})
    print(("PASS  " if ok else "FAIL  ") + name + (f": {detail}" if detail else ""), flush=True)
    return bool(ok)


def run(*args):
    done = subprocess.run([sys.executable, *args], capture_output=True, text=True, encoding="utf-8", timeout=900)
    if done.returncode != 0:
        raise RuntimeError(f"{args[0]} failed: {done.stderr.strip()[-500:]}")
    return done.stdout


@torch.no_grad()
def test_loss(model, data, T=64):
    n = (len(data) - 1) // T
    x, y = data[:n * T].view(n, T), data[1:n * T + 1].view(n, T)
    total = 0.0
    for a, b in zip(x.split(64), y.split(64)):
        logits = model(a)
        if logits.shape != (*a.shape, len(CHARS)):
            raise ValueError(f"logits have the shape {tuple(logits.shape)}, expected {(*a.shape, len(CHARS))}")
        total += F.cross_entropy(logits.flatten(0, 1).float(), b.flatten(), reduction="sum").item()
    return total / (n * T)


@torch.no_grad()
def looks_ahead(model, data):
    """Change everything after position t. The answers up to t must not move."""
    x = data[:64 * 4].view(4, 64)
    before = model(x)
    for t in (0, 5, 31, 62):
        other = x.clone()
        other[:, t + 1:] = (other[:, t + 1:] + 7) % len(CHARS)
        if not torch.allclose(model(other)[:, :t + 1], before[:, :t + 1], atol=1e-4):
            return True
    return False


@torch.no_grad()
def short_texts_work(model, data):
    full = model(data[None, :64])
    return all(torch.allclose(model(data[None, :t]), full[:, :t], atol=1e-4) for t in (1, 2, 17))


def main():
    missing = [f for f in FILES if not Path(f).exists()]
    check("required files", not missing, "missing: " + ", ".join(missing) if missing else "")
    tests = [t for f in Path(".").rglob("test_*.py") if "venv" not in str(f)
             for t in re.findall(r"^\s*def (test_\w+)", f.read_text(encoding="utf-8"), re.M)]
    check("at least 12 tests", len(tests) >= 12, f"found {len(tests)}")
    runs = [r for r in Path("runs.jsonl").read_text(encoding="utf-8").splitlines() if r.strip()] if Path("runs.jsonl").exists() else []
    check("at least 10 logged runs", len(runs) >= 10, f"found {len(runs)}")

    _, _, test = load()
    try:
        sys.path.insert(0, ".")
        from lm import load_model
        losses = {}
        for name, limit in LIMITS.items():
            model = load_model(f"checkpoints/{name}.pt")
            check(f"{name}: in evaluation mode", not model.training)
            check(f"{name}: does not look at later characters", not looks_ahead(model, test))
            check(f"{name}: accepts short texts", short_texts_work(model, test))
            losses[name] = test_loss(model, test)
            check(f"{name}: test loss at most {limit}", losses[name] <= limit, f"{losses[name]:.3f}")
        check("each model is better than the one before", losses["bigram"] > losses["mlp"] > losses["transformer"])
        check("not suspiciously good", min(losses.values()) > TOO_GOOD, "" if min(losses.values()) > TOO_GOOD else "look for a leak from the test text")
    except Exception as e:                                        # any error in the learner's code is a failed check
        check("the models load and run", False, f"{type(e).__name__}: {e}")

    try:
        with tempfile.TemporaryDirectory() as tmp:
            weights = []
            for i, seed in enumerate((3, 3, 4)):
                out = Path(tmp) / f"{i}.pt"
                run("train.py", "--model", "transformer", "--steps", "20", "--seed", str(seed), "--out", str(out))
                with torch.no_grad():
                    weights.append(load_model(str(out))(test[None, :64]))
            check("training is repeatable", torch.equal(weights[0], weights[1]))
            check("another seed gives another model", not torch.equal(weights[0], weights[2]))
    except Exception as e:
        check("train.py runs", False, f"{type(e).__name__}: {e}")

    try:
        base = ["sample.py", "--checkpoint", "checkpoints/transformer.pt", "--prompt", "ROMEO:", "--n", "200", "--temperature", "0.8", "--seed"]
        one, two, three = run(*base, "1"), run(*base, "1"), run(*base, "2")
        check("samples are repeatable", one == two)
        check("another seed gives another text", one != three)
        check("samples have the right form", one.startswith("ROMEO:") and 206 <= len(one) <= 208 and set(one) <= set(CHARS), f"{len(one)} characters")
    except Exception as e:
        check("sample.py runs", False, f"{type(e).__name__}: {e}")

    failed = sum(not r["passed"] for r in results)
    Path("check_report.json").write_text(json.dumps({"failed": failed, "results": results}, indent=1) + "\n", encoding="utf-8")
    print(f"\n{len(results)} checks, {failed} failed. Saved check_report.json")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
