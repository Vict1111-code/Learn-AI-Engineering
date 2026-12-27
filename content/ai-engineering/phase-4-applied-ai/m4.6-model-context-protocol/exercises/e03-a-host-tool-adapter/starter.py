def exposed_name(server, tool_name):
    raise NotImplementedError


def merge(servers, allow=None):
    raise NotImplementedError


def to_anthropic(tools):
    raise NotImplementedError


def to_openai(tools):
    raise NotImplementedError


def route_call(name, arguments, route):
    raise NotImplementedError
