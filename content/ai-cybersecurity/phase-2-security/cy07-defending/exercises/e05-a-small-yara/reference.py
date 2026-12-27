import fnmatch
import re


def compile_string(s):
    if "hex" in s:
        pairs = s["hex"].split()
        return re.compile(b"".join(b"." if p == "??" else re.escape(bytes.fromhex(p)) for p in pairs), re.S)
    return re.compile(re.escape(s["text"].encode("utf-8")), re.I if s.get("nocase") else 0)


def scan(rule, data):
    """True if the file has what the rule describes."""
    if "max_size" in rule and len(data) >= rule["max_size"]:
        return False
    found = {name for name, s in rule["strings"].items() if compile_string(s).search(data)}
    if any(name not in found for name in rule.get("require", [])):
        return False
    group = [n for n in rule["strings"] if fnmatch.fnmatchcase(n, rule.get("of", "*"))]
    need = rule.get("need", "any")
    need = len(group) if need == "all" else 1 if need == "any" else need
    return sum(n in found for n in group) >= need
