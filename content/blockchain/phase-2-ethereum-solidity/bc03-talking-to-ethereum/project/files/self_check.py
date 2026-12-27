"""Checks your payment watcher. It needs only Python, and it does not care which language you used.

    python self_check.py                     builds with Go if there is a go.mod, else runs paywatch.py
    python self_check.py ./my-program        or any other command
    python self_check.py --node main         only starts the practice node of one situation, so that you can try things yourself

It starts a small practice node on your own computer that answers JSON-RPC like a real Ethereum node, with invented data.
The answers are sealed: this file can see that an answer is wrong, but it cannot tell you the right one.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "test_data.json").read_text(encoding="utf-8"))
STATUSES = ("ship", "wait", "underpaid", "unpaid")
MAX_RANGE = 500
report, bad = [], 0


def say(ok, what, why=""):
    global bad
    bad += not ok
    line = f"ok    {what}" if ok else f"FAIL  {what}" + (f"\n        {why}" if why else "")
    print(line)
    report.append(line)


def seal(*parts):
    return hashlib.sha256("|".join(("bc03", *map(str, parts))).encode()).hexdigest()[:20]


class PracticeNode:
    """Answers the JSON-RPC methods that a payment watcher needs, from the state of one situation."""

    def __init__(self, state):
        self.s, self.calls, self.busy = state, [], state.get("busy", 0)
        self.lock = threading.Lock()

    def block(self, ref):
        tags = self.s["tags"]
        if ref in tags:
            n = tags[ref]
        elif isinstance(ref, str) and re.fullmatch(r"0x(0|[1-9a-f][0-9a-f]*)", ref):
            n = int(ref, 16)
        else:
            raise ValueError(f"invalid block tag or number: {ref!r}")
        return n

    def answer(self, method, params):
        s = self.s
        if method == "eth_chainId":
            return hex(s["chain_id"])
        if method == "eth_blockNumber":
            return hex(s["tags"]["latest"])
        if method == "eth_getBlockByNumber":
            n = self.block(params[0])
            if n > s["tags"]["latest"]:
                return None
            return {"number": hex(n), "hash": s["hashes"].get(str(n)) or "0x" + hashlib.sha256(f"bc03 block {n}".encode()).hexdigest(),
                    "timestamp": hex(s["t0"] + 12 * (n - s["first"]))}
        if method == "eth_call":
            call = params[0]
            if call.get("data", "")[:10] == "0x313ce567" and call.get("to", "").lower() in s["decimals"]:
                return "0x" + f"{s['decimals'][call['to'].lower()]:064x}"
            return "0x"
        if method == "eth_getLogs":
            f = params[0]
            start, end = self.block(f.get("fromBlock", "latest")), self.block(f.get("toBlock", "latest"))
            if end - start + 1 > MAX_RANGE:
                raise LookupError(f"query exceeds the maximum block range of {MAX_RANGE}")
            addresses = f.get("address")
            addresses = None if addresses is None else {a.lower() for a in ([addresses] if isinstance(addresses, str) else addresses)}
            out = []
            for log in s["logs"]:
                n = int(log["blockNumber"], 16)
                if not start <= n <= end or (addresses and log["address"].lower() not in addresses):
                    continue
                ok = True
                for i, want in enumerate(f.get("topics") or []):
                    if want is None:
                        continue
                    options = {w.lower() for w in ([want] if isinstance(want, str) else want)}
                    if i >= len(log["topics"]) or log["topics"][i].lower() not in options:
                        ok = False
                if ok:
                    out.append(log)
            return out
        raise NotImplementedError(method)

    def handle(self, body):
        with self.lock:
            self.calls.append(body.get("method"))
            if self.busy:
                self.busy -= 1
                return 429, None
        try:
            return 200, {"jsonrpc": "2.0", "id": body.get("id"), "result": self.answer(body["method"], body.get("params", []))}
        except NotImplementedError:
            return 200, {"jsonrpc": "2.0", "id": body.get("id"), "error": {"code": -32601, "message": "the method does not exist"}}
        except LookupError as e:
            return 200, {"jsonrpc": "2.0", "id": body.get("id"), "error": {"code": -32005, "message": str(e)}}
        except (ValueError, KeyError, TypeError, IndexError, AttributeError) as e:
            return 200, {"jsonrpc": "2.0", "id": body.get("id"), "error": {"code": -32602, "message": f"invalid params: {e}"}}


def serve(state):
    node = PracticeNode(state)

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
                code, answer = node.handle(body) if isinstance(body, dict) else (200, {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "send one request"}})
            except ValueError:
                code, answer = 200, {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
            data = b"" if answer is None else json.dumps(answer).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, node, f"http://127.0.0.1:{server.server_address[1]}/"


def find_command():
    if sys.argv[1:]:
        first = sys.argv[1]
        return [str(Path(first).resolve()) if Path(first).exists() else first, *(str(Path(a).resolve()) if Path(a).exists() else a for a in sys.argv[2:])]
    if (HERE / "go.mod").exists():
        program = HERE / ("paywatch.exe" if os.name == "nt" else "paywatch")
        try:
            built = subprocess.run(["go", "build", "-o", str(program), "."], cwd=HERE, capture_output=True, text=True)
        except FileNotFoundError:
            sys.exit("There is a go.mod, but the command 'go' was not found. Install Go, then open a new terminal.")
        if built.returncode:
            sys.exit("Your program does not build yet:\n" + built.stderr)
        return [str(program)]
    if (HERE / "paywatch.py").exists():
        return [sys.executable, str(HERE / "paywatch.py")]
    sys.exit("I found no go.mod and no paywatch.py here. Give me the command: python self_check.py ./my-program")


if "--node" in sys.argv:
    name = sys.argv[sys.argv.index("--node") + 1] if len(sys.argv) > sys.argv.index("--node") + 1 else "main"
    case = next((c for c in DATA["cases"] if c["name"] == name), None)
    if case is None:
        sys.exit("Situations: " + ", ".join(c["name"] for c in DATA["cases"]))
    (HERE / "orders.json").write_text(json.dumps(DATA["orders"], indent=1), encoding="utf-8")
    server, node, url = serve(DATA["states"][case["state"]])
    print(f"The practice node for '{name}' ({case['story']}) answers at {url}\nThe orders are in orders.json. Press Ctrl+C to stop.")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        sys.exit(0)

command = find_command()
CRASH = re.compile(r"Traceback \(most recent|panic: |goroutine \d|at .*\.js:\d|Exception in thread")


def run(*arguments, cwd):
    try:
        r = subprocess.run([*command, *map(str, arguments)], cwd=cwd, capture_output=True, encoding="utf-8", errors="replace",
                           timeout=120, stdin=subprocess.DEVNULL, env={**os.environ, "PYTHONUTF8": "1"})
    except subprocess.TimeoutExpired:
        return -1, "", "it did not stop after 120 seconds."
    return r.returncode, r.stdout.replace("\r", ""), r.stderr.replace("\r", "")


if __name__ == "__main__":
    labels = {o["order"]: o["story"] for o in DATA["orders"]}
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "orders.json").write_text(json.dumps([{k: v for k, v in o.items() if k != "story"} for o in DATA["orders"]], indent=1), encoding="utf-8")
        for number, case in enumerate(DATA["cases"], 1):
            name = case["name"]
            print(f"\n{number}. {case['story']} ({name})")
            server, node, url = serve(DATA["states"][case["state"]])
            code, out, err = run(url, "orders.json", "--json", cwd=t)
            server.shutdown()
            if case.get("refuse"):
                say(code == 2 and not CRASH.search(out + err) and bool((out + err).strip()), case["refuse"],
                    f"Exit code {code}. It must stop with a sentence and exit code 2, and ship nothing. {(err or out).strip()[:200]}")
                say(not re.search(r'"ship"|\bship it\b', out, re.I), "nothing is shipped", "It could not check, and it still said ship.")
                continue
            try:
                got = json.loads(out)
                rows = {r["order"]: r for r in got["orders"]}
            except (ValueError, KeyError, TypeError):
                say(False, "--json prints one JSON object with the orders", f"Exit code {code}. {(err or out).strip()[:300]}")
                continue
            say(seal(name, "finalized", got.get("finalized")) == case["finalized"], "the number of the last final block", "Ask the node for the block called 'finalized'.")
            for o in DATA["orders"]:
                r = rows.get(o["order"])
                if r is None:
                    say(False, labels[o["order"]], "This order is missing in your answer.")
                    continue
                if r.get("status") not in STATUSES or seal(name, o["order"], r.get("status")) != case["status"][o["order"]]:
                    say(False, labels[o["order"]], f"Your status {r.get('status')!r} is not right.")
                elif seal(name, o["order"], str(r.get("finalized")), str(r.get("pending")), str(r.get("refund"))) != case["amounts"][o["order"]]:
                    say(False, labels[o["order"]], "The status is right, but finalized, pending or refund is not. They are whole units of the token, as text.")
                else:
                    say(True, labels[o["order"]])

        print("\nN. the same answer for a person, and wrong input")
        server, node, url = serve(DATA["states"]["main"])
        code, out, err = run(url, "orders.json", cwd=t)
        say(code == 0 and not out.lstrip().startswith("{") and all(o["order"] in out for o in DATA["orders"]),
            "without --json, one sentence for every order", (err or out).strip()[:200])
        say(re.search(r"refund", out, re.I) is not None, "it says when to give money back")
        (t / "broken.json").write_text("[{this is not JSON")
        (t / "bad-address.json").write_text(json.dumps([{"order": "X-1", "address": "0x1234", "amount": "5", "created_block": 1}]))
        (t / "bad-amount.json").write_text(json.dumps([{"order": "X-2", "address": DATA["orders"][0]["address"], "amount": "0.0000001", "created_block": 1}]))
        for what, arguments in (("no arguments", ()), ("an orders file that does not exist", (url, "nowhere.json")),
                                ("an orders file that is not JSON", (url, "broken.json")),
                                ("an address that is too short", (url, "bad-address.json")),
                                ("an amount smaller than the token can pay", (url, "bad-amount.json")),
                                ("a node that does not answer", ("http://127.0.0.1:9/", "orders.json"))):
            code, out, err = run(*arguments, cwd=t)
            why = ""
            if CRASH.search(out + err):
                why = "The program crashed. A crash is not an answer."
            elif code != 2:
                why = f"The exit code was {code}. It is 2 when the program could not check."
            elif not (out + err).strip():
                why = "It stopped without a word."
            elif re.search(r"\bship it\b|\"ship\"", out, re.I):
                why = "It could not check, and it still said ship."
            say(not why, what, why)
        server.shutdown()

    def git(*arguments):
        try:
            r = subprocess.run(["git", *arguments], cwd=HERE, capture_output=True, encoding="utf-8", errors="replace")
        except FileNotFoundError:
            return ""
        return r.stdout if r.returncode == 0 else ""

    print("\nR. the repository")
    commits = len(git("log", "--oneline").split("\n")) - 1
    say(commits >= 8, "at least 8 commits", f"I found {max(commits, 0)}. Commit after every small step that works.")
    tests = 0
    for f in [*HERE.glob("*_test.go"), *HERE.glob("test_*.py"), *HERE.glob("tests/test_*.py")]:
        tests += len(re.findall(r"^func Test\w*\(|^def test_\w*\(", f.read_text(encoding="utf-8"), re.M))
    say(tests >= 10, "at least 10 tests of your own", f"I found {tests}. Test against a fake node of your own, not against this file.")
    readme = (HERE / "README.md").read_text(encoding="utf-8").lower() if (HERE / "README.md").exists() else ""
    say(all(h in readme for h in ("how to use it", "what ship means", "what it does not check")),
        'README.md has the parts "How to use it", "What ship means" and "What it does not check"')
    say((HERE / "runbook.md").exists(), "runbook.md is there")
    keys = sorted(n for n in git("log", "--all", "--name-only", "--format=").split("\n") if n.endswith((".env", ".key")))
    say(not keys, "no .env or key file in the repository, not even in an old commit", f"I found {', '.join(keys)}. A provider's URL with a key in it is a secret.")

    end = f"\n{'Everything passes.' if not bad else f'{bad} to repair. Start with the first one.'}"
    print(end)
    (HERE / "self_check.txt").write_text("\n".join([*report, end]) + "\n", encoding="utf-8")
    sys.exit(bool(bad))
