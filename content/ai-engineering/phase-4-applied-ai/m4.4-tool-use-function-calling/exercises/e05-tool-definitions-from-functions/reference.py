import inspect
import re
from typing import Literal, get_args, get_origin, get_type_hints

SIMPLE = {str: "string", int: "integer", float: "number", bool: "boolean"}


def _schema_for(hint):
    if hint in SIMPLE:
        return {"type": SIMPLE[hint]}
    if get_origin(hint) is list and get_args(hint) == (str,):
        return {"type": "array", "items": {"type": "string"}}
    if get_origin(hint) is Literal and all(isinstance(a, str) for a in get_args(hint)):
        return {"type": "string", "enum": list(get_args(hint))}
    raise ValueError(f"unsupported type hint {hint!r}")


def tool_from_function(fn):
    name = fn.__name__
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", name):
        raise ValueError(f"bad tool name {name!r}")
    doc = inspect.getdoc(fn) or ""
    first, _, rest = doc.partition("\n\n")
    description = " ".join(line.strip() for line in first.splitlines() if line.strip())
    if len(description) < 20:
        raise ValueError(f"{name}: write a real description")
    arg_docs = {}
    for line in rest.splitlines():
        m = re.match(r"\s*([A-Za-z_][A-Za-z0-9_]*):\s*(.+)$", line)
        if m:
            arg_docs[m.group(1)] = m.group(2).strip()
    hints = get_type_hints(fn)
    props, required = {}, []
    for pname, param in inspect.signature(fn).parameters.items():
        if pname not in hints:
            raise ValueError(f"{name}: argument {pname} has no type hint")
        prop = _schema_for(hints[pname])
        if pname in arg_docs:
            prop["description"] = arg_docs[pname]
        if param.default is inspect.Parameter.empty:
            required.append(pname)
        else:
            prop["default"] = param.default
        props[pname] = prop
    return {"name": name, "description": description,
            "parameters": {"type": "object", "properties": props, "required": required, "additionalProperties": False}}


def page_result(rows, page=1, page_size=20, fields=None):
    if page < 1 or page_size < 1:
        raise ValueError("page and page_size start at 1")
    total = len(rows)
    start = (page - 1) * page_size
    chunk = rows[start:start + page_size]
    if fields is not None:
        chunk = [{f: r.get(f) for f in fields} for r in chunk]
    if not chunk:
        note = f"no results on page {page} of {total}"
    else:
        note = f"showing {start + 1}-{start + len(chunk)} of {total}"
        if start + len(chunk) < total:
            note += f"; ask with page={page + 1}"
    return {"items": chunk, "total": total, "page": page, "note": note}
