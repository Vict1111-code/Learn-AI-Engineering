def steps(text):
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        keyword, _, args = line.partition(" ")
        out.append((keyword.upper(), args.strip()))
    return out


def sources(args):
    words = [w for w in args.split() if not w.startswith("--")]
    return words[:-1]


def touches(source, path):
    if source in (".", "./"):
        return True
    folder = source.rstrip("/")
    return path == source or path == folder or path.startswith(folder + "/")


def rebuilt(text, changed):
    out, dirty = [], False
    for number, (keyword, args) in enumerate(steps(text), start=1):
        if not dirty and keyword in ("COPY", "ADD"):
            dirty = any(touches(s, p) for s in sources(args) for p in changed)
        if dirty:
            out.append(number)
    return out


def rebuild_seconds(text, changed, seconds):
    return round(sum(seconds[n - 1] for n in rebuilt(text, changed)), 1)
