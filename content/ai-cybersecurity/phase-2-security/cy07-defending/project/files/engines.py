"""Three small detection engines for the lab: Sigma, YARA and Suricata, each for a part of the real language.

    from engines import load_sigma, sigma_matches, load_yara, yara_matches, load_suricata, suricata_matches

They are here so that you can test your rules on any computer, with only Python and PyYAML. They understand less than
the real tools, but what they understand, they read in the same way. A rule that works here is written in the real
syntax, so you can later give it to sigma-cli, yara or Suricata. Where the real tool can do more, the docstring says so.

You do not need to change this file. It only reads text. It runs nothing and connects to nothing.
"""
import fnmatch
import re

import yaml

# ---------------------------------------------------------------- a tiny reader for conditions, used by Sigma and YARA


def _tokens(text):
    return re.findall(r"\(|\)|[$#]?[A-Za-z_][\w*]*|\d+(?:KB|MB)?|0x[0-9a-fA-F]+|==|>=|<=|!=|<|>|\S", text)


class _Parser:
    """Reads `a and not (b or 1 of c*)`. `atom` turns one simple piece into a function of the context."""

    def __init__(self, text, atom):
        self.t, self.i, self.atom = _tokens(text), 0, atom

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self, want=None):
        tok = self.peek()
        if tok is None or (want and tok != want):
            raise ValueError(f"expected {want or 'more'} in the condition, found {tok}")
        self.i += 1
        return tok

    def parse(self):
        f = self.either()
        if self.peek() is not None:
            raise ValueError(f"I do not understand '{self.peek()}' in the condition")
        return f

    def either(self):
        f = self.both()
        while self.peek() == "or":
            self.take()
            a, b = f, self.both()
            f = lambda c, a=a, b=b: a(c) or b(c)
        return f

    def both(self):
        f = self.single()
        while self.peek() == "and":
            self.take()
            a, b = f, self.single()
            f = lambda c, a=a, b=b: a(c) and b(c)
        return f

    def single(self):
        if self.peek() == "not":
            self.take()
            a = self.single()
            return lambda c: not a(c)
        if self.peek() == "(":
            self.take()
            f = self.either()
            self.take(")")
            return f
        return self.atom(self)


# ---------------------------------------------------------------- Sigma


def load_sigma(text):
    """One rule from the text of a .yml file. It raises ValueError if something important is missing."""
    rule = yaml.safe_load(text)
    if not isinstance(rule, dict):
        raise ValueError("a Sigma rule is a YAML mapping")
    for key in ("title", "logsource", "detection"):
        if key not in rule:
            raise ValueError(f"the rule has no {key}")
    det = rule["detection"]
    if not isinstance(det, dict) or "condition" not in det:
        raise ValueError("detection needs a condition")
    names = [k for k in det if k != "condition"]
    rule["_test"] = _sigma_condition(str(det["condition"]), names)
    for name in names:
        _check_selection(det[name], name)
    return rule


def _check_selection(sel, name):
    items = sel if isinstance(sel, list) else [sel]
    for item in items:
        if not isinstance(item, dict):
            raise ValueError(f"{name}: a selection is a mapping of field: value, or a list of them")
        for key in item:
            for mod in str(key).split("|")[1:]:
                if mod not in ("contains", "startswith", "endswith", "all", "re"):
                    raise ValueError(f"{name}: this engine does not know the modifier {mod}")


def _sigma_condition(text, names):
    def atom(p):
        tok = p.take()
        if p.peek() == "of":                                   # 1 of selection_*, all of them
            p.take()
            target = p.take()
            group = names if target == "them" else [n for n in names if fnmatch.fnmatchcase(n, target)]
            if not group:
                raise ValueError(f"no selection is called {target}")
            if tok == "all":
                return lambda c: all(c(n) for n in group)
            need = int(tok)
            return lambda c: sum(bool(c(n)) for n in group) >= need
        if tok not in names:
            raise ValueError(f"the condition names {tok}, but there is no such selection")
        return lambda c: c(tok)
    return _Parser(text, atom).parse()


def _field(event, name):
    """`requestParameters.bucketName` looks inside nested mappings, as Sigma does for JSON logs."""
    if name in event:
        return event[name]
    value = event
    for part in name.split("."):
        if not isinstance(value, dict) or part not in value:
            return None
        value = value[part]
    return value


def _one_value(have, want, mods):
    if want is None:
        return have is None
    if have is None:
        return False
    if isinstance(have, (list, tuple)):
        return any(_one_value(h, want, mods) for h in have)
    have, want = str(have), str(want)
    if "re" in mods:
        return re.search(want, have) is not None
    have, want = have.lower(), want.lower()                     # Sigma compares without capital letters
    if "contains" in mods:
        want = f"*{want}*"
    elif "startswith" in mods:
        want = f"{want}*"
    elif "endswith" in mods:
        want = f"*{want}"
    return fnmatch.fnmatchcase(have, want)


def _selection(sel, event):
    if isinstance(sel, list):                                 # a list of mappings: one of them is enough
        return any(_selection(s, event) for s in sel)
    for key, want in sel.items():                             # every field of one mapping must fit
        name, *mods = str(key).split("|")
        have = _field(event, name)
        wants = want if isinstance(want, list) else [want]
        test = all if "all" in mods else any                  # a list of values: one is enough, unless |all
        if not test(_one_value(have, w, mods) for w in wants):
            return False
    return True


def sigma_matches(rule, event, logsource=None):
    """True if the event fits the rule. With logsource, the rule must also be meant for this kind of log."""
    if logsource is not None:
        for key, value in (rule.get("logsource") or {}).items():
            if str(logsource.get(key, "")).lower() != str(value).lower():
                return False
    det = rule["detection"]
    return rule["_test"](lambda name: _selection(det[name], event))


# ---------------------------------------------------------------- YARA

_SIZES = {"KB": 1024, "MB": 1024 * 1024}


def load_yara(text):
    """All rules in the text of a .yar file, as a list. Text strings (nocase), hex strings with ??, and conditions with
    and, or, not, any/all/N of them, any of ($a*), #a >= N and filesize. The real yara knows much more."""
    rules = []
    body = re.sub(r"//[^\n]*|/\*.*?\*/", "", text, flags=re.S)
    for m in re.finditer(r"rule\s+(\w+)\s*(?::[\w\s]+)?\{(.*?)\n\s*\}", body, re.S):
        name, inner = m.group(1), m.group(2)
        parts = re.split(r"^\s*(meta|strings|condition)\s*:", inner, flags=re.M)
        sections = {parts[i]: parts[i + 1] for i in range(1, len(parts) - 1, 2)}
        if "condition" not in sections:
            raise ValueError(f"{name}: no condition")
        strings = {}
        for line in (sections.get("strings") or "").splitlines():
            line = line.strip()
            if not line:
                continue
            s = re.fullmatch(r'(\$\w+)\s*=\s*(?:"((?:[^"\\]|\\.)*)"\s*((?:\w+\s*)*)|\{([0-9A-Fa-f?\s]+)\})', line)
            if not s:
                raise ValueError(f"{name}: I cannot read the string line: {line}")
            ident, txt, mods, hexes = s.groups()
            if txt is not None:
                mods = set((mods or "").split())
                if mods - {"nocase", "ascii", "fullword"}:
                    raise ValueError(f"{name}: this engine does not know {sorted(mods - {'nocase', 'ascii', 'fullword'})}")
                raw = bytes(txt.encode().decode("unicode_escape"), "latin-1")
                pattern = re.escape(raw)
                if "fullword" in mods:
                    pattern = rb"(?<![A-Za-z0-9_])" + pattern + rb"(?![A-Za-z0-9_])"
                strings[ident] = re.compile(pattern, re.I if "nocase" in mods else 0)
            else:
                pairs = hexes.split()
                if not pairs or any(not re.fullmatch(r"[0-9A-Fa-f?]{2}", p) for p in pairs):
                    raise ValueError(f"{name}: a hex string is pairs like 4B 4F or ??")
                strings[ident] = re.compile(b"".join(b"." if p == "??" else re.escape(bytes.fromhex(p)) for p in pairs), re.S)
        meta = {}
        for line in (sections.get("meta") or "").splitlines():
            mm = re.fullmatch(r'\s*(\w+)\s*=\s*"?(.*?)"?\s*', line)
            if mm:
                meta[mm.group(1)] = mm.group(2)
        rules.append({"name": name, "meta": meta, "strings": strings,
                      "_test": _yara_condition(sections["condition"].strip(), list(strings))})
    if not rules:
        raise ValueError("no rule found. A rule looks like: rule Name { strings: ... condition: ... }")
    return rules


def _yara_condition(text, names):
    def group(p):
        if p.peek() == "them":
            p.take()
            return names
        p.take("(")
        found = []
        while p.peek() != ")":
            tok = p.take()
            if tok != ",":
                found += [n for n in names if fnmatch.fnmatchcase(n, tok)]
        p.take(")")
        return found

    def number(tok):
        if tok.startswith("0x"):
            return int(tok, 16)
        m = re.fullmatch(r"(\d+)(KB|MB)?", tok)
        if not m:
            raise ValueError(f"{tok} is not a number")
        return int(m.group(1)) * _SIZES.get(m.group(2), 1)

    def compare(left, op, right):
        return {"<": left < right, ">": left > right, "<=": left <= right, ">=": left >= right,
                "==": left == right, "!=": left != right}[op]

    def atom(p):
        tok = p.take()
        if tok in ("any", "all") or tok.isdigit():
            if p.peek() == "of":
                p.take()
                members = group(p)
                if not members:
                    raise ValueError("this 'of' names no strings")
                need = len(members) if tok == "all" else 1 if tok == "any" else int(tok)
                return lambda c: sum(bool(c["hits"][n]) for n in members) >= need
        if tok.startswith("$"):
            if tok not in names:
                raise ValueError(f"{tok} is not defined in strings")
            return lambda c: bool(c["hits"][tok])
        if tok.startswith("#"):
            ident = "$" + tok[1:]
            if ident not in names:
                raise ValueError(f"{ident} is not defined in strings")
            op, right = p.take(), number(p.take())
            return lambda c: compare(len(c["hits"][ident]), op, right)
        if tok == "filesize":
            op, right = p.take(), number(p.take())
            return lambda c: compare(c["size"], op, right)
        if tok in ("true", "false"):
            return lambda c: tok == "true"
        raise ValueError(f"I do not understand '{tok}' in the condition")
    return _Parser(text, atom).parse()


def yara_matches(rule, data):
    """True if the bytes fit the rule."""
    hits = {ident: list(rx.finditer(data)) for ident, rx in rule["strings"].items()}
    return rule["_test"]({"hits": hits, "size": len(data)})


# ---------------------------------------------------------------- Suricata

_BUFFERS = {"http.uri": ("http", "uri"), "http.host": ("http", "host"), "http.user_agent": ("http", "user_agent"),
            "http.method": ("http", "method"), "dns.query": ("dns", "query"), "tls.sni": ("tls", "sni")}


def load_suricata(text):
    """All rules in a .rules file. Only `alert`, the protocols http, dns and tls, the sticky buffers in _BUFFERS,
    content and nocase. Real Suricata also reads packets, flows, pcre and much more."""
    rules = []
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.fullmatch(r"(alert|drop|pass|reject)\s+(\w+)\s+(\S+)\s+(\S+)\s+(->|<>)\s+(\S+)\s+(\S+)\s*\((.*)\)", line)
        if not m:
            raise ValueError(f"line {number}: a rule is: alert http any any -> any any (msg:\"...\"; ... sid:1; rev:1;)")
        action, proto, *_, options = m.groups()
        parts = [p.strip() for p in re.findall(r'(?:[^;"\\]|\\.|"(?:[^"\\]|\\.)*")+', options) if p.strip()]
        rule = {"action": action, "proto": proto, "msg": None, "sid": None, "contents": [], "line": number}
        buffer = None
        for part in parts:
            key, _, value = part.partition(":")
            key, value = key.strip(), value.strip()
            if key == "msg":
                rule["msg"] = value.strip('"')
            elif key == "sid":
                rule["sid"] = int(value)
            elif key in _BUFFERS:
                if _BUFFERS[key][0] != proto:
                    raise ValueError(f"line {number}: {key} is a buffer for {_BUFFERS[key][0]}, but the rule is for {proto}")
                buffer = key
            elif key == "content":
                if buffer is None:
                    raise ValueError(f"line {number}: say first which buffer, for example http.uri; then content")
                text_ = value.strip('"').replace('\\"', '"').replace("\\;", ";").replace("\\\\", "\\")
                rule["contents"].append({"buffer": buffer, "text": text_, "nocase": False})
            elif key == "nocase":
                if not rule["contents"]:
                    raise ValueError(f"line {number}: nocase belongs to the content before it")
                rule["contents"][-1]["nocase"] = True
            elif key in ("rev", "classtype", "reference", "metadata", "flow", "priority", "target"):
                pass
            else:
                raise ValueError(f"line {number}: this engine does not know {key}")
        if not rule["msg"] or rule["sid"] is None or not rule["contents"]:
            raise ValueError(f"line {number}: every rule needs msg, at least one content, and a sid")
        rules.append(rule)
    return rules


def suricata_matches(rule, record):
    """True if one record of network.jsonl fits the rule: every content is in its buffer."""
    if record.get("proto") != rule["proto"]:
        return False
    for c in rule["contents"]:
        section, field = _BUFFERS[c["buffer"]]
        have = str((record.get(section) or {}).get(field, ""))
        want = c["text"]
        if c["nocase"]:
            have, want = have.lower(), want.lower()
        if want not in have:
            return False
    return True
