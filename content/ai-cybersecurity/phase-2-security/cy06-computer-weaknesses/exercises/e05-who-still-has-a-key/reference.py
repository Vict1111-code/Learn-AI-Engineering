NOBODY = 65534


def lines(text, separator=None):
    return [line.strip().split(separator) for line in text.splitlines() if line.strip()]


def review(passwd, group, status, staff, admins, admin_groups):
    """Every account that should not be as it is: (rule, name)."""
    found, main_group = set(), {}
    for name, _, uid, gid, _, _, shell in lines(passwd, ":"):
        uid, can_log_in = int(uid), not shell.endswith(("/nologin", "/false", "/sync"))
        main_group.setdefault(gid, []).append(name)
        if uid == 0 and name != "root":
            found.add(("second-root", name))
        elif 0 < uid < 1000 and can_log_in:
            found.add(("service-login", name))
        elif uid >= 1000 and uid != NOBODY and can_log_in and name not in staff:
            found.add(("old-account", name))
    for name, _, gid, members in lines(group, ":"):
        if name in admin_groups:
            for person in [m.strip() for m in members.split(",")] + main_group.get(gid, []):
                if person and person != "root" and person not in admins:
                    found.add(("admin-group", person))
    for name, state, *_ in lines(status):
        if state == "NP":
            found.add(("no-password", name))
    return sorted(found)
