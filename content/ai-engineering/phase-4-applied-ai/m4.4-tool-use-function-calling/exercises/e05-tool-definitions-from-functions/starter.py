import inspect
import re
from typing import Literal, get_args, get_origin, get_type_hints


def tool_from_function(fn):
    return {"name": fn.__name__, "description": inspect.getdoc(fn) or "", "parameters": {"type": "object", "properties": {}}}


def page_result(rows, page=1, page_size=20, fields=None):
    return {"items": rows, "total": len(rows), "page": page, "note": ""}
