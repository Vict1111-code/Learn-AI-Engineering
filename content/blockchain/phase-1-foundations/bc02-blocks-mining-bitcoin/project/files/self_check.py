"""Checks your chain checker. It needs only Python, and it does not care which language you used.

    python self_check.py                     builds with Go if there is a go.mod, else runs chaincheck.py
    python self_check.py ./my-program        or any other command
    python self_check.py --samples           only makes the folder "samples", so that you can try things yourself

The answers are sealed: this file can see that an answer is wrong, but it cannot tell you the right one.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "test_data.json").read_text(encoding="utf-8"))
DESK = DATA["desk_address"]
DECISIONS = ("credit", "wait", "not-in-best-chain")
report, bad = [], 0


def say(ok, what, why=""):
    global bad
    bad += not ok
    line = f"ok    {what}" if ok else f"FAIL  {what}" + (f"\n        {why}" if why else "")
    print(line)
    report.append(line)


def seal(*parts):
    return hashlib.sha256("|".join(("bc02", *map(str, parts))).encode()).hexdigest()[:20]


def write_samples(folder):
    folder.mkdir(exist_ok=True)
    for name, chain in DATA["chains"].items():
        (folder / f"{name}.json").write_text(json.dumps(chain, indent=1), encoding="utf-8")
    (folder / "README.txt").write_text(
        f"The deposit address of the desk is {DESK}\n\n" + "\n".join(
            f"{c['name']}: {c['story']}.\n  chaincheck {c['chain']}.json {DESK} --now {c['now']} --confirmations {c['confirmations']}\n"
            for c in DATA["cases"]), encoding="utf-8")


def find_command():
    if sys.argv[1:]:
        first = sys.argv[1]
        return [str(Path(first).resolve()) if Path(first).exists() else first, *(str(Path(a).resolve()) if Path(a).exists() else a for a in sys.argv[2:])]
    if (HERE / "go.mod").exists():
        program = HERE / ("chaincheck.exe" if os.name == "nt" else "chaincheck")
        try:
            built = subprocess.run(["go", "build", "-o", str(program), "."], cwd=HERE, capture_output=True, text=True)
        except FileNotFoundError:
            sys.exit("There is a go.mod, but the command 'go' was not found. Install Go, then open a new terminal.")
        if built.returncode:
            sys.exit("Your program does not build yet:\n" + built.stderr)
        return [str(program)]
    if (HERE / "chaincheck.py").exists():
        return [sys.executable, str(HERE / "chaincheck.py")]
    sys.exit("I found no go.mod and no chaincheck.py here. Give me the command: python self_check.py ./my-program")


if "--samples" in sys.argv:
    write_samples(HERE / "samples")
    sys.exit("Made the folder 'samples'. Read samples/README.txt for the commands.")

command = find_command()
CRASH = re.compile(r"Traceback \(most recent|panic: |goroutine \d|at .*\.js:\d|Exception in thread")


def run(*arguments, cwd):
    try:
        r = subprocess.run([*command, *map(str, arguments)], cwd=cwd, capture_output=True, encoding="utf-8", errors="replace",
                           timeout=120, stdin=subprocess.DEVNULL, env={**os.environ, "PYTHONUTF8": "1"})
    except subprocess.TimeoutExpired:
        return -1, "", "it did not stop after 120 seconds."
    return r.returncode, r.stdout.replace("\r", ""), r.stderr.replace("\r", "")


with tempfile.TemporaryDirectory() as tmp:
    t = Path(tmp)
    write_samples(t)
    answers = {}

    for number, case in enumerate(DATA["cases"], 1):
        name = case["name"]
        print(f"\n{number}. {case['story']} ({name})")
        code, out, err = run(f"{case['chain']}.json", DESK, "--now", case["now"], "--confirmations", case["confirmations"], "--json", cwd=t)
        try:
            got = json.loads(out)
            assert isinstance(got, dict) and isinstance(got.get("rejected"), dict) and isinstance(got.get("deposits"), list)
        except (ValueError, AssertionError):
            say(False, "--json prints one JSON object with tip, height, rejected and deposits",
                f"Exit code {code}. {(err or out).strip()[:300]}")
            continue
        answers[name] = got
        say(seal(name, "tip", got.get("tip")) == case["tip"], "the tip of the best chain",
            "Not the block that I expected. Which chain has the most work? Of two equals, the first one seen stays.")
        say(seal(name, "height", got.get("height")) == case["height"], "the height of the tip", "The first block has height 0.")
        for block, info in case["blocks"].items():
            verdict = got["rejected"].get(block, "valid")
            right = seal(name, block, verdict) == info["seal"]
            if right and not info["label"]:
                continue
            why = ""
            if not right:
                if verdict == "valid":
                    why = "You accepted it. A careful node refuses it."
                elif seal(name, block, "valid") == info["seal"]:
                    why = f"You refused it with {verdict!r}, and it is valid."
                else:
                    why = f"You refused it with {verdict!r}. That is not the first rule that it breaks."
            say(right, info["label"] or f"block {block[:16]}… is judged right", why)
        wrong_blocks = [b for b, e in case["blocks"].items() if seal(name, b, got["rejected"].get(b, "valid")) != e["seal"]]
        say(not wrong_blocks, f"all {len(case['blocks'])} blocks are judged right", f"{len(wrong_blocks)} are not, see above." if wrong_blocks else "")
        extra = sorted(set(got["rejected"]) - set(case["blocks"]))
        say(not extra, "no names in 'rejected' that are not blocks of the file", f"For example {extra[:2]}. A block without a header is named by its place: #0, #1, …")
        deps = got["deposits"]
        say(len(deps) == case["deposit_count"], f"{case['deposit_count']} outputs pay the desk, in all blocks of the file",
            f"You listed {len(deps)}. Look at every block, also the refused ones and the side branches.")
        wrong = []
        for d in deps:
            try:
                if d["decision"] not in DECISIONS or seal(name, d["txid"], d["index"], d["value"], d["confirmations"], d["decision"]) not in case["deposits"]:
                    wrong.append(f"{d['txid'][:16]}…:{d['index']}, {d['confirmations']} confirmations, {d['decision']}")
            except (KeyError, TypeError):
                wrong.append(repr(d)[:80])
        say(not wrong, "every deposit has the right confirmations and decision",
            "Not right: " + "; ".join(wrong[:3]) + ". Count confirmations only on the best chain, its tip is 1.")

    print("\n6. the same answer without --json, for a person")
    case = DATA["cases"][0]
    code, out, err = run(f"{case['chain']}.json", DESK, "--now", case["now"], "--confirmations", case["confirmations"], cwd=t)
    got = answers.get(case["name"], {})
    say(code == 0 and not out.lstrip().startswith("{"), "a person gets sentences, not JSON", (err or out).strip()[:200])
    missing = [d["txid"][:16] for d in got.get("deposits", []) if d.get("txid", "")[:16] not in out]
    say(got and not missing, "every deposit is named with the first 16 characters of its txid", f"Missing: {', '.join(missing[:3])}")
    say(re.search(r"\bnot\b", out, re.I) is not None and re.search(r"\bcredit\b", out, re.I) is not None,
        "it says in words what to credit and what not to credit")
    say(all(got.get("rejected") and k[:16] in out for k in got.get("rejected", {})), "every refused block is named, with a reason",
        "A person who sees only 'invalid' asks why, and asks you.")

    print("\n7. wrong input gets a sentence, not a crash")
    (t / "broken.json").write_text("{this is not JSON")
    (t / "empty.json").write_text(json.dumps({"params": DATA["chains"]["main"]["params"], "blocks": []}))
    for what, arguments, want in (
        ("no arguments", (), 2),
        ("no --now", ("main.json", DESK, "--confirmations", 6), 2),
        ("zero confirmations", ("main.json", DESK, "--now", case["now"], "--confirmations", 0), 2),
        ("a file that does not exist", ("nowhere.json", DESK, "--now", case["now"], "--confirmations", 6), 2),
        ("a file that is not JSON", ("broken.json", DESK, "--now", case["now"], "--confirmations", 6), 2),
        ("a chain without blocks", ("empty.json", DESK, "--now", case["now"], "--confirmations", 6), 0),
    ):
        code, out, err = run(*arguments, cwd=t)
        why = ""
        if CRASH.search(out + err):
            why = "The program crashed. A crash is not an answer, and a crash at a desk means that somebody guesses."
        elif code != want:
            why = f"The exit code was {code}. It is 2 when the program could not check, and 0 when it could." 
        elif not (out + err).strip():
            why = "It stopped without a word."
        elif want == 2 and re.search(r"\bcredit it\b", out, re.I):
            why = "It could not check, and it still advised to credit."
        say(not why, what, why)


def git(*arguments):
    try:
        r = subprocess.run(["git", *arguments], cwd=HERE, capture_output=True, encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return ""
    return r.stdout if r.returncode == 0 else ""


print("\n8. the repository")
commits = len(git("log", "--oneline").split("\n")) - 1
say(commits >= 8, "at least 8 commits", f"I found {max(commits, 0)}. Commit after every small step that works.")
tests = 0
for f in [*HERE.glob("*_test.go"), *HERE.glob("test_*.py"), *HERE.glob("tests/test_*.py")]:
    tests += len(re.findall(r"^func Test\w*\(|^def test_\w*\(", f.read_text(encoding="utf-8"), re.M))
say(tests >= 12, "at least 12 tests of your own", f"I found {tests}. One for every rule, and one for every edge of a rule.")
readme = (HERE / "README.md").read_text(encoding="utf-8").lower() if (HERE / "README.md").exists() else ""
say(all(h in readme for h in ("how to use it", "what a credit means", "what it does not check")),
    'README.md has the parts "How to use it", "What a credit means" and "What it does not check"')
say((HERE / "deposit-policy.md").exists(), "deposit-policy.md is there")

end = f"\n{'Everything passes.' if not bad else f'{bad} to repair. Start with the first one.'}"
print(end)
(HERE / "self_check.txt").write_text("\n".join([*report, end]) + "\n", encoding="utf-8")
sys.exit(bool(bad))
