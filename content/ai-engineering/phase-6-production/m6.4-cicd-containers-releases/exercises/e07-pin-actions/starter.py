def uses(text):
    raise NotImplementedError


def kind(version):
    raise NotImplementedError


def problem(ref, trusted=("actions", "github")):
    return None


def audit(text, trusted=("actions", "github")):
    return []


def has_default_permissions(text):
    raise NotImplementedError
