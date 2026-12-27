def validate(args, schema):
    """Return a list of problems; empty means the args fit the schema."""
    problems = []
    for field, spec in schema.items():
        if spec.get("required") and field not in args:
            problems.append(f"{field} is required")
        elif field in args and not isinstance(args[field], spec["type"]):
            problems.append(f"{field} must be {spec['type'].__name__}")
    # TODO: reject fields that are not in the schema
    return problems
