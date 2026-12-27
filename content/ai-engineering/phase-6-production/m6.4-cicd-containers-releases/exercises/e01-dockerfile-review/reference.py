import re

SECRET = re.compile(r"KEY|SECRET|TOKEN|PASSWORD", re.I)


def instructions(text):
    out, buf = [], ""
    for line in text.splitlines():
        s = line.strip()
        if not buf and (not s or s.startswith("#")):
            continue
        part = s[:-1].strip() if s.endswith("\\") else s
        buf = f"{buf} {part}" if buf else part
        if not s.endswith("\\"):
            word, _, rest = buf.partition(" ")
            out.append((word.upper(), rest.strip()))
            buf = ""
    return out


def review(text):
    ins = instructions(text)
    found = []
    froms = [a.split()[0] for k, a in ins if k == "FROM" and a]
    image = froms[-1] if froms else ""
    name = image.split("/")[-1]
    if "@sha256:" not in image and (":" not in name or name.endswith(":latest")):
        found.append("unpinned-base")
    users = [a.split(":")[0] for k, a in ins if k == "USER"]
    if not users or users[-1] in ("root", "0"):
        found.append("runs-as-root")
    whole = next((i for i, (k, a) in enumerate(ins) if k in ("COPY", "ADD") and a.split()[:1] in (["."], ["./"])), None)
    pip = next((i for i, (k, a) in enumerate(ins) if k == "RUN" and "pip install" in a), None)
    if whole is not None and (pip is None or whole < pip):
        found.append("cache-busting-copy")
    if any(k in ("ENV", "ARG") and SECRET.search(a.split("=")[0].split()[0] if a else "") for k, a in ins):
        found.append("secret-in-image")
    if not any(k == "HEALTHCHECK" for k, _ in ins):
        found.append("no-healthcheck")
    cmds = [a for k, a in ins if k == "CMD"] or [a for k, a in ins if k == "ENTRYPOINT"]
    if not cmds or not cmds[-1].startswith("["):
        found.append("shell-form-cmd")
    return found
