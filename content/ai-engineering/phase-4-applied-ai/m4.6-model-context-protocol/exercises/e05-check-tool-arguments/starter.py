import json


def check_arguments(schema, args):
    # Only checks the required names.
    return [f"missing required argument: {n}" for n in schema.get("required", []) if n not in args]


def call_tool(schema, args, fn):
    raise NotImplementedError
