"""Smoke-test an MCP server over stdio, with no SDK.

Usage:
    python mcp_smoke.py -- python -m helpcentre_server
    python mcp_smoke.py --call search_articles '{"query": "refund"}' -- python server.py

It starts the server as a subprocess, then checks the things that most often break:
  * every line the server writes to stdout is one valid JSON-RPC message (logs belong on stderr);
  * the server answers server/discover (current protocol) or, failing that, the legacy initialize handshake;
  * tools/list works, following nextCursor pages, and every tool has a valid name, a description and an inputSchema;
  * an unknown tool is a protocol error, and each --call you give returns a result you can read.
Exit code 0 means every check passed. Only the standard library is used.
"""
import argparse
import json
import queue
import re
import subprocess
import sys
import threading

MODERN = "2026-07-28"
LEGACY = "2025-11-25"
NAME = re.compile(r"^[A-Za-z0-9_.\-]{1,128}$")


class Server:
    def __init__(self, command, timeout):
        self.proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE, text=True, bufsize=1)
        self.timeout = timeout
        self.lines = queue.Queue()
        self.bad_lines = []
        self.next_id = 1
        self.modern = True
        threading.Thread(target=self._read, daemon=True).start()
        threading.Thread(target=self._drain_stderr, daemon=True).start()

    def _read(self):
        for line in self.proc.stdout:
            line = line.rstrip("\n")
            if not line:
                continue
            try:
                self.lines.put(json.loads(line))
            except json.JSONDecodeError:
                self.bad_lines.append(line)

    def _drain_stderr(self):
        for _ in self.proc.stderr:
            pass

    def _meta(self):
        return {"io.modelcontextprotocol/protocolVersion": MODERN,
                "io.modelcontextprotocol/clientCapabilities": {},
                "io.modelcontextprotocol/clientInfo": {"name": "mcp-smoke", "version": "1.0"}}

    def send(self, method, params=None, notify=False, meta=True):
        params = dict(params or {})
        if meta and self.modern:
            params["_meta"] = self._meta()
        msg = {"jsonrpc": "2.0", "method": method, "params": params}
        if not notify:
            msg["id"] = self.next_id
            self.next_id += 1
        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()
        if notify:
            return None
        while True:
            try:
                reply = self.lines.get(timeout=self.timeout)
            except queue.Empty:
                return None
            if reply.get("id") == msg["id"]:
                return reply

    def close(self):
        try:
            self.proc.stdin.close()
            self.proc.wait(timeout=3)
        except Exception:  # noqa: BLE001
            self.proc.kill()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--call", nargs=2, action="append", default=[], metavar=("TOOL", "JSON_ARGS"))
    parser.add_argument("--timeout", type=float, default=10.0)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("give the server command after --")

    failures = []

    def check(ok, label):
        print(("PASS " if ok else "FAIL ") + label)
        if not ok:
            failures.append(label)

    server = Server(command, args.timeout)
    try:
        reply = server.send("server/discover")
        if reply and "result" in reply:
            versions = reply["result"].get("supportedVersions", [])
            check(MODERN in versions, f"server/discover answered, versions {versions}")
        elif reply and reply.get("error", {}).get("code") == -32022:
            check(False, f"modern server without {MODERN}: {reply['error'].get('data')}")
        else:
            server.modern = False
            init = server.send("initialize", {"protocolVersion": LEGACY, "capabilities": {},
                                              "clientInfo": {"name": "mcp-smoke", "version": "1.0"}}, meta=False)
            check(bool(init and "result" in init), "legacy initialize handshake answered")
            server.send("notifications/initialized", notify=True, meta=False)

        tools, cursor, pages = [], None, 0
        while True:
            params = {"cursor": cursor} if cursor else {}
            listed = server.send("tools/list", params)
            if not listed or "result" not in listed:
                check(False, f"tools/list answered (got {listed})")
                break
            tools += listed["result"].get("tools", [])
            cursor = listed["result"].get("nextCursor")
            pages += 1
            if not cursor or pages > 50:
                break
        check(bool(tools), f"tools/list returned {len(tools)} tool(s) in {pages} page(s)")
        names = [t.get("name", "") for t in tools]
        check(len(names) == len(set(names)), "tool names are unique")
        for t in tools:
            check(bool(NAME.match(t.get("name", ""))), f"valid name: {t.get('name')!r}")
            check(len(t.get("description", "")) >= 20, f"{t.get('name')}: description of at least 20 characters")
            check(isinstance(t.get("inputSchema"), dict) and t["inputSchema"].get("type") == "object",
                  f"{t.get('name')}: inputSchema is an object schema")

        unknown = server.send("tools/call", {"name": "no_such_tool_xyz", "arguments": {}})
        check(bool(unknown and "error" in unknown), "unknown tool is a protocol error")

        for tool, raw in args.call:
            result = server.send("tools/call", {"name": tool, "arguments": json.loads(raw)})
            ok = bool(result and "result" in result and isinstance(result["result"].get("content"), list))
            if ok:
                text = " ".join(b.get("text", "") for b in result["result"]["content"] if b.get("type") == "text")
                flag = "isError" if result["result"].get("isError") else "ok"
                print(f"     {tool} -> {flag}: {text[:200]}")
            check(ok, f"tools/call {tool} returned content")

        check(not server.bad_lines, f"stdout carried only JSON-RPC ({len(server.bad_lines)} stray line(s))")
        for line in server.bad_lines[:3]:
            print(f"     stray stdout line: {line[:120]!r}")
    finally:
        server.close()

    print(f"\n{len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
