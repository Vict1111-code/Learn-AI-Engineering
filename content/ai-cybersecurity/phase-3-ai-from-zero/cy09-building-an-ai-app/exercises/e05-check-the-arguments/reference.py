def validate(args, schema):
    """Return a list of problems; empty means the args fit the schema."""
    problems = []
    for field, spec in schema.items():
        t = spec["type"]
        if field not in args:
            if spec.get("required"):
                problems.append(f"{field} is required")
            continue
        value = args[field]
        ok = isinstance(value, t) and not (t is int and isinstance(value, bool))
        if not ok:
            problems.append(f"{field} must be {t.__name__}")
    for field in args:
        if field not in schema:
            problems.append(f"{field} is not allowed")
    return problems
