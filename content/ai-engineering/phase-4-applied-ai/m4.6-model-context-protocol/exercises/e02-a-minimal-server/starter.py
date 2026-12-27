class ToolError(Exception):
    pass


class ToolServer:
    def __init__(self, name, version, page_size=2, supported_versions=("2026-07-28",)):
        raise NotImplementedError

    def add_tool(self, name, description, input_schema, fn):
        raise NotImplementedError

    def handle(self, msg):
        raise NotImplementedError
