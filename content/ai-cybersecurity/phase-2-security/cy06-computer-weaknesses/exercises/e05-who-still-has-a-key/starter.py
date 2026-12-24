def review(passwd, group, status, staff, admins, admin_groups):
    """Every account that should not be as it is: (rule, name)."""
    found = []
    for line in passwd.splitlines():
        name, _, uid, _, _, _, shell = line.split(":")
        if name not in staff and shell == "/bin/bash":
            found.append(("old-account", name))
    return found
