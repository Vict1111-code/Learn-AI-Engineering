def exposed_name(server, tool_name):
    raw = f"{server}__{tool_name}"
    name = "".join(c if (c.isascii() and c.isalnum()) or c in "_-" else "_" for c in raw)
    if len(name) > 64:
        raise ValueError(f"exposed name too long: {name}")
    return name


def merge(servers, allow=None):
    tools, route, seen = [], {}, set()
    for server in sorted(servers):
        for tool in servers[server]:
            name = exposed_name(server, tool["name"])
            if name in seen:
                raise ValueError(f"two tools share the exposed name {name}")
            seen.add(name)
            if allow is not None and name not in allow:
                continue
            route[name] = (server, tool["name"])
            tools.append({"name": name, "description": tool["description"], "input_schema": tool["inputSchema"]})
    return tools, route


def to_anthropic(tools):
    return [{"name": t["name"], "description": t["description"], "input_schema": t["input_schema"]} for t in tools]


def to_openai(tools):
    return [{"type": "function", "name": t["name"], "description": t["description"], "parameters": t["input_schema"]}
            for t in tools]


def route_call(name, arguments, route):
    if name not in route:
        raise KeyError(name)
    server, original = route[name]
    return server, original, arguments
