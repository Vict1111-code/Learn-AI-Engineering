import ast


def last_name(node):
    """'execute' for db.execute, 'Markup' for Markup."""
    if isinstance(node, ast.Attribute):
        return node.attr
    return node.id if isinstance(node, ast.Name) else ""


def fixed(node):
    return isinstance(node, ast.Constant) and isinstance(node.value, str)


def glued(node):
    if isinstance(node, ast.JoinedStr):
        return any(isinstance(part, ast.FormattedValue) for part in node.values)
    if isinstance(node, ast.BinOp):
        return isinstance(node.op, (ast.Add, ast.Mod))
    return isinstance(node, ast.Call) and last_name(node.func) == "format"


def reasons(node):
    if isinstance(node, ast.Assign) and fixed(node.value):
        if any(last_name(t).lower().endswith("secret_key") for t in node.targets):
            yield "secret in the code"
    if not isinstance(node, ast.Call):
        return
    name, first = last_name(node.func), node.args[0] if node.args else None
    switched_on = {k.arg for k in node.keywords if isinstance(k.value, ast.Constant) and k.value.value is True}
    if name in ("execute", "executemany", "executescript") and first is not None and glued(first):
        yield "glued SQL"
    if ast.unparse(node.func) == "os.system" or "shell" in switched_on:
        yield "shell"
    if name == "Markup" and first is not None and not fixed(first):
        yield "unescaped HTML"
    if name == "render_template_string" and first is not None and not fixed(first):
        yield "template from data"
    if "debug" in switched_on:
        yield "debug mode"


def look(source):
    """The lines where a human should look, with the reason."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        raise ValueError("This is not valid Python, so I cannot read it.") from None
    return sorted({(node.lineno, reason) for node in ast.walk(tree) for reason in reasons(node)})
