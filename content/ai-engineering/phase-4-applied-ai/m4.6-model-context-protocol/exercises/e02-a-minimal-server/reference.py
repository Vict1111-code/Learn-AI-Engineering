import json
import re

NAME = re.compile(r"^[A-Za-z0-9_.\-]{1,128}$")
META_KEYS = ("io.modelcontextprotocol/protocolVersion", "io.modelcontextprotocol/clientCapabilities")
TYPES = {"string": (str,), "integer": (int,), "number": (int, float), "boolean": (bool,), "array": (list,), "object": (dict,)}


class ToolError(Exception):
    pass


def _type_ok(value, expected):
    if expected not in TYPES:
        return True
    if expected in ("integer", "number") and isinstance(value, bool):
        return False
    return isinstance(value, TYPES[expected])


def _problem(schema, args):
    if not isinstance(args, dict):
        return "arguments must be an object"
    props = schema.get("properties", {})
    for key in schema.get("required", []):
        if key not in args:
            return f"missing required argument: {key}"
    for key, value in args.items():
        if key in props:
            expected = props[key].get("type")
            if expected and not _type_ok(value, expected):
                return f"argument {key} must be of type {expected}"
        elif schema.get("additionalProperties") is False:
            return f"unexpected argument: {key}"
    return None


class ToolServer:
    def __init__(self, name, version, page_size=2, supported_versions=("2026-07-28",)):
        self.name, self.version, self.page_size = name, version, page_size
        self.supported = list(supported_versions)
        self.tools = {}

    def add_tool(self, name, description, input_schema, fn):
        if not isinstance(name, str) or not NAME.match(name):
            raise ValueError(f"bad tool name: {name!r}")
        if name in self.tools:
            raise ValueError(f"duplicate tool name: {name}")
        self.tools[name] = {"name": name, "description": description, "inputSchema": input_schema, "fn": fn}

    def _ok(self, id_, result):
        return {"jsonrpc": "2.0", "id": id_, "result": {"resultType": "complete", **result}}

    def _err(self, id_, code, message, data=None):
        error = {"code": code, "message": message}
        if data is not None:
            error["data"] = data
        return {"jsonrpc": "2.0", "id": id_, "error": error}

    def handle(self, msg):
        if "id" not in msg:
            return None
        id_, params = msg["id"], msg.get("params") or {}
        meta = params.get("_meta") or {}
        for key in META_KEYS:
            if key not in meta:
                return self._err(id_, -32602, f"Missing required _meta field: {key}")
        version = meta[META_KEYS[0]]
        if version not in self.supported:
            return self._err(id_, -32022, "Unsupported protocol version",
                             {"supported": list(self.supported), "requested": version})
        method = msg.get("method")
        if method == "server/discover":
            return self._ok(id_, {"supportedVersions": list(self.supported), "capabilities": {"tools": {}},
                                  "_meta": {"io.modelcontextprotocol/serverInfo": {"name": self.name, "version": self.version}}})
        if method == "tools/list":
            return self._list(id_, params)
        if method == "tools/call":
            return self._call(id_, params)
        return self._err(id_, -32601, "Method not found")

    def _list(self, id_, params):
        cursor = params.get("cursor")
        start = 0
        if cursor is not None:
            if not (isinstance(cursor, str) and cursor.isdigit() and 0 < int(cursor) < len(self.tools)):
                return self._err(id_, -32602, "Invalid cursor")
            start = int(cursor)
        items = list(self.tools.values())[start:start + self.page_size]
        result = {"tools": [{k: t[k] for k in ("name", "description", "inputSchema")} for t in items]}
        if start + self.page_size < len(self.tools):
            result["nextCursor"] = str(start + self.page_size)
        return self._ok(id_, result)

    def _call(self, id_, params):
        name = params.get("name")
        tool = self.tools.get(name)
        if tool is None:
            return self._err(id_, -32602, f"Unknown tool: {name}")
        args = params.get("arguments", {})
        problem = _problem(tool["inputSchema"], args)
        if problem:
            return self._ok(id_, {"content": [{"type": "text", "text": f"Invalid arguments: {problem}"}], "isError": True})
        try:
            out = tool["fn"](**args)
        except ToolError as e:
            return self._ok(id_, {"content": [{"type": "text", "text": str(e)}], "isError": True})
        except Exception:  # noqa: BLE001
            return self._ok(id_, {"content": [{"type": "text", "text": "Internal tool error"}], "isError": True})
        if isinstance(out, dict):
            return self._ok(id_, {"content": [{"type": "text", "text": json.dumps(out)}],
                                  "structuredContent": out, "isError": False})
        return self._ok(id_, {"content": [{"type": "text", "text": str(out)}], "isError": False})
