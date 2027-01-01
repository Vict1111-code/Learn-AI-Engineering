class Client:
    def __init__(self, versions=("2026-07-28", "2025-11-25"), name="support-host"):
        self.versions = list(versions)
        self.version = self.versions[0]
        self.name = name
        self.next_id = 1
        self.waiting = {}

    def request(self, method, params=None):
        given = dict(params or {})
        body = dict(given)
        body["_meta"] = {
            "io.modelcontextprotocol/protocolVersion": self.version,
            "io.modelcontextprotocol/clientCapabilities": {},
            "io.modelcontextprotocol/clientInfo": {"name": self.name, "version": "1.0"},
        }
        msg = {"jsonrpc": "2.0", "id": self.next_id, "method": method, "params": body}
        self.waiting[self.next_id] = (method, given)
        self.next_id += 1
        return msg

    def notify(self, method, params=None):
        return {"jsonrpc": "2.0", "method": method, "params": dict(params or {})}

    def pending(self):
        return sorted(self.waiting)

    def receive(self, msg):
        mid = msg.get("id")
        if mid is None or mid not in self.waiting or ("result" not in msg and "error" not in msg):
            return ("unexpected", None)
        method, params = self.waiting.pop(mid)
        if "error" in msg:
            err = msg["error"]
            if err.get("code") == -32022:
                theirs = (err.get("data") or {}).get("supported", [])
                common = [v for v in self.versions if v in theirs]
                if common:
                    self.version = common[0]
                    return ("retry", self.request(method, params))
            return ("error", (err.get("code"), err.get("message")))
        result = msg["result"]
        if result.get("isError"):
            text = " ".join(b.get("text", "") for b in result.get("content", []) if b.get("type") == "text")
            return ("tool_error", text)
        return ("ok", result)
