import re

SECRET_WORDS = ("KEY", "SECRET", "TOKEN", "PASSWORD")


def _instructions(text):
    """(line, WORD, rest) for every instruction, continuations joined."""
    out, buf, start = [], "", 0
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not buf and (not line or line.startswith("#")):
            continue
        if not buf:
            start = number
        if line.endswith("\\"):
            buf += line[:-1] + " "
            continue
        buf += line
        word, _, rest = buf.strip().partition(" ")
        out.append((start, word.upper(), rest.strip()))
        buf = ""
    if buf:
        word, _, rest = buf.strip().partition(" ")
        out.append((start, word.upper(), rest.strip()))
    return out


def _image_unpinned(image, stages):
    if image.lower() in stages or image == "scratch" or "@" in image:
        return False
    name = image.rsplit("/", 1)[-1]
    if ":" not in name:
        return True
    return name.rsplit(":", 1)[1] == "latest"


def _set_names(rest):
    parts = rest.split()
    if not parts:
        return []
    if "=" in parts[0]:
        return [(p.split("=", 1)[0], True) for p in parts if "=" in p]
    return [(parts[0], len(parts) > 1)]


def lint_dockerfile(text: str) -> list:
    found = []
    stages, stage_starts = set(), []
    inst = _instructions(text)
    for i, (line, word, rest) in enumerate(inst):
        if word == "FROM":
            parts = rest.split()
            image = next((p for p in parts if not p.startswith("--")), "")
            if _image_unpinned(image, stages):
                found.append((line, "pin-base-image"))
            if len(parts) >= 3 and parts[-2].upper() == "AS":
                stages.add(parts[-1].lower())
            stage_starts.append(i)
    bounds = stage_starts + [len(inst)]
    for s in range(len(stage_starts)):
        block = inst[bounds[s]:bounds[s + 1]]
        for j, (line, word, rest) in enumerate(block):
            if word == "COPY":
                srcs = [p for p in rest.split() if not p.startswith("--")]
                if srcs and srcs[0] in (".", "./") and any(
                        w == "RUN" and "pip install" in r for _, w, r in block[j + 1:]):
                    found.append((line, "copy-before-install"))
            if word in ("ENV", "ARG"):
                for name, has_value in _set_names(rest):
                    if has_value and any(w in name.upper() for w in SECRET_WORDS):
                        found.append((line, "secret-in-image"))
    if stage_starts:
        last = inst[stage_starts[-1]:]
        users = [r.split()[0] if r else "" for _, w, r in last if w == "USER"]
        if not users or users[-1].split(":")[0] in ("root", "0"):
            found.append((last[0][0], "no-root"))
    if not any(w == "LABEL" for _, w, _ in inst):
        found.append((0, "add-labels"))
    return sorted(set(found))
