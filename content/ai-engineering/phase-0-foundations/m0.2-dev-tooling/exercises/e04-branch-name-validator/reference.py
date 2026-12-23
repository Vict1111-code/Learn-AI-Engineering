import re

TYPES = {"feat", "fix", "docs", "chore", "refactor", "test", "hotfix"}
_SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_VER = re.compile(r"^\d+\.\d+\.\d+$")


def validate_branch(name: str) -> tuple:
    if name in {"main", "develop"}:
        return True, ""
    if name.count("/") != 1:
        return False, "name must look like type/short-description"
    kind, rest = name.split("/")
    if kind == "release":
        return (True, "") if _VER.match(rest) else (False, "release version must be MAJOR.MINOR.PATCH")
    if kind not in TYPES:
        return False, f"unknown type {kind!r}"
    if not 3 <= len(rest) <= 40:
        return False, "description must be 3 to 40 characters"
    if not _SLUG.match(rest):
        return False, "description must be lowercase letters, digits and single hyphens"
    return True, ""
