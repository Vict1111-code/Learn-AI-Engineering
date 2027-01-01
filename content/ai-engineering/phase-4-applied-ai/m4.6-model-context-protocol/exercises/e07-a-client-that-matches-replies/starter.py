class Client:
    def __init__(self, versions=("2026-07-28", "2025-11-25"), name="support-host"):
        self.version = versions[0]

    def request(self, method, params=None):
        return {"jsonrpc": "2.0", "id": 1, "method": method, "params": dict(params or {})}

    def notify(self, method, params=None):
        raise NotImplementedError

    def pending(self):
        return []

    def receive(self, msg):
        return ("ok", msg.get("result"))
