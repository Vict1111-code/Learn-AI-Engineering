"""Checks your certificate checker. It needs only Python, and it does not care which language you used.

    python self_check.py                     builds with Go if there is a go.mod, else runs certcheck.py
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
WORDS = ("GENUINE", "EDITED", "UNKNOWN SIGNER", "CANCELLED")
report, bad = [], 0


def say(ok, what, why=""):
    global bad
    bad += not ok
    line = f"ok    {what}" if ok else f"FAIL  {what}" + (f"\n        {why}" if why else "")
    print(line)
    report.append(line)


def seal(*parts):
    return hashlib.sha256("|".join(("bc01", *parts)).encode()).hexdigest()[:20]


def write_samples(folder):
    folder.mkdir(exist_ok=True)
    for name, text in DATA["files"].items():
        (folder / name).write_bytes(text.encode())
    for name, content in DATA["signature_files"].items():
        (folder / f"{name}.sig.json").write_text(json.dumps(content, indent=2), encoding="utf-8")
    (folder / "registry.json").write_text(json.dumps(DATA["registry"], indent=2), encoding="utf-8")
    (folder / "test.key").write_text(DATA["seed"] + "\n")


def find_command():
    if sys.argv[1:]:
        first = sys.argv[1]
        return [str(Path(first).resolve()) if Path(first).exists() else first, *(str(Path(a).resolve()) if Path(a).exists() else a for a in sys.argv[2:])]
    if (HERE / "go.mod").exists():
        program = HERE / ("certcheck.exe" if os.name == "nt" else "certcheck")
        try:
            built = subprocess.run(["go", "build", "-o", str(program), "."], cwd=HERE, capture_output=True, text=True)
        except FileNotFoundError:
            sys.exit("There is a go.mod, but the command 'go' was not found. Install Go, then open a new terminal.")
        if built.returncode:
            sys.exit("Your program does not build yet:\n" + built.stderr)
        return [str(program)]
    if (HERE / "certcheck.py").exists():
        return [sys.executable, str(HERE / "certcheck.py")]
    sys.exit("I found no go.mod and no certcheck.py here. Give me the command: python self_check.py ./my-program")


if "--samples" in sys.argv:
    write_samples(HERE / "samples")
    sys.exit("Made the folder 'samples'. Try: verify samples/ada.pdf samples/ada.sig.json samples/registry.json")

command = find_command()


def run(*arguments, cwd):
    try:
        r = subprocess.run([*command, *arguments], cwd=cwd, capture_output=True, encoding="utf-8", errors="replace", timeout=60, stdin=subprocess.DEVNULL, env={**os.environ, "PYTHONUTF8": "1"})
    except subprocess.TimeoutExpired:
        return -1, "", "it did not stop after 60 seconds. Is it waiting for somebody to type?"
    return r.returncode, r.stdout.replace("\r", ""), r.stderr.replace("\r", "")


CRASH = re.compile(r"Traceback \(most recent|panic: |goroutine \d|at .*\.js:\d|Exception in thread")

with tempfile.TemporaryDirectory() as tmp:
    t = Path(tmp)
    write_samples(t)

    print("\n1. verify: the right word")
    for case in DATA["cases"]:
        code, out, err = run("verify", case["pdf"], case["signature_file"] + ".sig.json", "registry.json", cwd=t)
        lines = out.strip().split("\n")
        word = lines[0].strip()
        if word not in WORDS:
            say(False, case["what"], f"The first line must be one of {', '.join(WORDS)}. It was {word[:60]!r}. {err.strip()[:200]}")
        elif seal(case["pdf"], case["signature_file"], word) != case["sealed"]:
            say(False, case["what"], f"You answered {word}. That is not right. ({case['pdf']}, {case['signature_file']}.sig.json)")
        elif len(lines) < 2 or len(lines[1].split()) < 5:
            say(False, case["what"], "The word is right. The second line must be a sentence that an employer understands.")
        elif (code == 0) != (word == "GENUINE") or code not in (0, 1):
            say(False, case["what"], f"The word is right, but the exit code was {code}. It is 0 for GENUINE, and 1 for the other three.")
        elif word == "GENUINE" and not all(DATA["signature_files"][case["signature_file"]][f] in out for f in ("name", "course", "issued")):
            say(False, case["what"], "Show the name, the course and the date, so that the employer can compare them with the paper.")
        else:
            say(True, case["what"])
    (t / "another-name.pdf").write_bytes((t / "ada.pdf").read_bytes())
    _, out, _ = run("verify", "another-name.pdf", "ada.sig.json", "registry.json", cwd=t)
    say(out.startswith("GENUINE"), "the PDF was given another file name", "The name of a file is not part of what was signed.")

    print("\n2. sign: exactly the agreed bytes")
    for case in DATA["sign"]:
        pdf, *rest = case["arguments"]
        signature_file = t / f"{pdf}.sig.json"
        signature_file.unlink(missing_ok=True)
        code, out, err = run("sign", "test.key", pdf, *rest, cwd=t)
        what = f"sign {pdf} for {rest[1]}"
        try:
            made = json.loads(signature_file.read_text(encoding="utf-8"))
            given = {"id": rest[0], "name": rest[1], "course": rest[2], "issued": rest[3], "key": DATA["public"], "sha256": hashlib.sha256((t / pdf).read_bytes()).hexdigest()}
            wrong = [f for f, v in given.items() if made.get(f) != v]
            if wrong:
                say(False, what, f"In {pdf}.sig.json, look at: {', '.join(wrong)}.")
            else:
                say(seal(*case["arguments"], str(made.get("signature"))) == case["sealed"], what,
                    "The fields are right and the signature is not. So the signed bytes are different: the order, the line breaks, the last line break, or UTF-8.")
        except (OSError, ValueError):
            say(False, what, f"No readable {pdf}.sig.json was made. {(err or out).strip()[:200]}")

    print("\n3. keygen: one key, for one owner")
    code, out, err = run("keygen", "academy.key", cwd=t)
    key_file, public = t / "academy.key", out.strip()
    seed = key_file.read_text().strip() if key_file.exists() else ""
    say(code == 0 and re.fullmatch(r"[0-9a-f]{64}", seed) is not None, "the key file holds 64 hex characters and nothing else", (err or "Save the 32-byte seed as hex, on one line.").strip()[:200])
    say(re.fullmatch(r"[0-9a-f]{64}", public) is not None and public != seed, "only the public key is printed", "The output must be the 64 hex characters of the public key, and nothing else.")
    say(not seed or seed not in out + err, "the private key is never shown")
    code, out, err = run("keygen", "academy.key", cwd=t)
    say(code != 0 and seed != "" and key_file.read_text().strip() == seed, "a second keygen refuses, and the first key is still there", "All old certificates depend on this file.")
    if os.name != "nt":
        say(key_file.exists() and key_file.stat().st_mode & 0o077 == 0, "nobody else on this computer can read the key", "Set the permission when you create the file, not afterwards.")
    run("keygen", "second.key", cwd=t)
    say((t / "second.key").exists() and (t / "second.key").read_text().strip() != seed, "a second key is different", "Use the secure random source of the operating system.")
    run("sign", "academy.key", "ene.pdf", "NEW-1", "Ene Agada", "Networking", "2026-09-01", cwd=t)
    (t / "mine.json").write_text(json.dumps({"academy": "My Academy", "keys": [{"key": public, "from": "2026-01-01", "until": "", "status": "active"}], "issued": {}, "cancelled": []}))
    _, out, _ = run("verify", "ene.pdf", "ene.pdf.sig.json", "mine.json", cwd=t)
    say(out.startswith("GENUINE"), "your own key, your own signature, your own check: they fit together", f"The answer was {out.strip()[:80]!r}.")

    print("\n4. wrong input gets a sentence, not a crash")
    (t / "broken.sig.json").write_text("this is not JSON")
    (t / "bad.key").write_text(seed[:-1] + "x\n")
    good = ("Ada Obi", "Web development", "2026-07-31")
    for what, arguments in {
        "no arguments": (), "a command that does not exist": ("print",),
        "a PDF that does not exist": ("verify", "nobody.pdf", "ada.sig.json", "registry.json"),
        "a signature file that is not JSON": ("verify", "ada.pdf", "broken.sig.json", "registry.json"),
        "a damaged key file": ("sign", "bad.key", "ada.pdf", "A-1", *good),
        "an ID with a line break": ("sign", "test.key", "ada.pdf", "A-1\n2026-01-01", *good),
        "a name with a line break": ("sign", "test.key", "ada.pdf", "A-1", "Ada\nWeb", *good[1:]),
        "an empty name": ("sign", "test.key", "ada.pdf", "A-1", "", *good[1:]),
        "30 February": ("sign", "test.key", "ada.pdf", "A-1", *good[:2], "2026-02-30"),
        "a date in another form": ("sign", "test.key", "ada.pdf", "A-1", *good[:2], "31/07/2026"),
    }.items():
        (t / "ada.pdf.sig.json").unlink(missing_ok=True)
        code, out, err = run(*arguments, cwd=t)
        why = ""
        if code == 0:
            why = "It said that everything is fine (exit code 0)."
        elif CRASH.search(out + err):
            why = "The program crashed. A crash is not an answer."
        elif not (out + err).strip():
            why = "It stopped without a word."
        elif seed and seed[:-1] in out + err:
            why = "The message shows the key."
        elif out.split("\n")[0].strip() in WORDS:
            why = "It gave a verdict, although it could not check anything."
        elif (t / "ada.pdf.sig.json").exists():
            why = "It complained, and it still wrote a signature file."
        say(not why, what, why)


def git(*arguments):
    try:
        r = subprocess.run(["git", *arguments], cwd=HERE, capture_output=True, encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return ""
    return r.stdout if r.returncode == 0 else ""


print("\n5. the repository")
commits = len(git("log", "--oneline").split("\n")) - 1
say(commits >= 8, "at least 8 commits", f"I found {max(commits, 0)}. Commit after every small step that works.")
names = {n for n in git("log", "--all", "--name-only", "--format=").split("\n") if n}
keys = sorted(n for n in names if n.endswith((".key", ".pem")))
say(not keys, "no key file, not even in an old commit", f"I found {', '.join(keys)}. Deleting it now does not help: the history keeps it. Make a new key.")
ignore = (HERE / ".gitignore").read_text(encoding="utf-8") if (HERE / ".gitignore").exists() else ""
say("*.key" in ignore.split(), ".gitignore keeps key files out", "Add a line with *.key, before the first commit.")
readme = (HERE / "README.md").read_text(encoding="utf-8").lower() if (HERE / "README.md").exists() else ""
say("what it proves" in readme and "what it does not prove" in readme, 'README.md has the parts "What it proves" and "What it does not prove"')
say((HERE / "key-plan.md").exists(), "key-plan.md is there")

end = f"\n{'Everything passes.' if not bad else f'{bad} to repair. Start with the first one.'}"
print(end)
(HERE / "self_check.txt").write_text("\n".join([*report, end]) + "\n", encoding="utf-8")
sys.exit(bool(bad))
