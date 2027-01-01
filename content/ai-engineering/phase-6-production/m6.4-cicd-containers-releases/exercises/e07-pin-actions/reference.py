import re

SHA = re.compile(r"[0-9a-f]{40}")
TAG = re.compile(r"v?\d+(\.\d+)*")


def uses(text):
    out = []
    for number, line in enumerate(text.splitlines(), start=1):
        s = line.strip()
        if s.startswith("- "):
            s = s[2:].strip()
        if s.startswith("uses:"):
            ref = s[len("uses:"):].split("#", 1)[0].strip().strip("'\"")
            out.append((number, ref))
    return out


def kind(version):
    if SHA.fullmatch(version):
        return "sha"
    if TAG.fullmatch(version):
        return "tag"
    return "branch"


def problem(ref, trusted=("actions", "github")):
    if ref.startswith("./"):
        return None
    if ref.startswith("docker://"):
        return None if "@sha256:" in ref else "unpinned-docker"
    if "@" not in ref:
        return "no-version"
    name, version = ref.rsplit("@", 1)
    k = kind(version)
    if k == "branch":
        return "branch"
    if k == "tag" and name.split("/", 1)[0] not in trusted:
        return "tag-on-third-party"
    return None


def audit(text, trusted=("actions", "github")):
    return [(n, ref, p) for n, ref in uses(text) if (p := problem(ref, trusted))]


def has_default_permissions(text):
    return any(line.startswith("permissions:") for line in text.splitlines())
