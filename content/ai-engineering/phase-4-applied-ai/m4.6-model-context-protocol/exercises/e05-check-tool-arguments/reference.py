import json
import re

TYPES = {
    "string": lambda v: isinstance(v, str),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
    "array": lambda v: isinstance(v, list),
    "object": lambda v: isinstance(v, dict),
}


def _check_value(key, value, prop):
    errors = []
    kind = prop.get("type")
    if kind and not TYPES[kind](value):
        return [f"{key}: expected {kind}"]
    if "enum" in prop and value not in prop["enum"]:
        errors.append(f"{key}: must be one of " + ", ".join(str(v) for v in prop["enum"]))
    if isinstance(value, str):
        if "minLength" in prop and len(value) < prop["minLength"]:
            errors.append(f"{key}: at least {prop['minLength']} characters")
        if "maxLength" in prop and len(value) > prop["maxLength"]:
            errors.append(f"{key}: at most {prop['maxLength']} characters")
        if "pattern" in prop and not re.search(prop["pattern"], value):
            errors.append(f"{key}: does not match {prop['pattern']}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in prop and value < prop["minimum"]:
            errors.append(f"{key}: must be at least {prop['minimum']}")
        if "maximum" in prop and value > prop["maximum"]:
            errors.append(f"{key}: must be at most {prop['maximum']}")
    return errors


def check_arguments(schema, args):
    if not isinstance(args, dict):
        return ["arguments must be an object"]
    props = schema.get("properties", {})
    errors = [f"missing required argument: {n}" for n in schema.get("required", []) if n not in args]
    for key in sorted(args):
        if key not in props:
            if schema.get("additionalProperties") is False:
                errors.append(f"unexpected argument: {key}")
            continue
        errors.extend(_check_value(key, args[key], props[key]))
    return errors


def _error(text):
    return {"resultType": "complete", "content": [{"type": "text", "text": text}], "isError": True}


def call_tool(schema, args, fn):
    errors = check_arguments(schema, args)
    if errors:
        return _error("Invalid arguments: " + "; ".join(errors))
    try:
        result = fn(**args)
    except Exception as e:
        return _error(str(e))
    return {"resultType": "complete", "content": [{"type": "text", "text": json.dumps(result, sort_keys=True)}],
            "structuredContent": result, "isError": False}
