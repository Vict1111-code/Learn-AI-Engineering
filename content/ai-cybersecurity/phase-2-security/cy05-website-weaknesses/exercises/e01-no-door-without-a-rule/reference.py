from flask import url_for

ROLES = ("nobody", "nurse", "manager")


def gets_in(answer):
    if answer.status_code in (301, 302, 303) and answer.headers["Location"].startswith("/login"):
        return False
    return answer.status_code < 400


def check_doors(app, table, client_for, values):
    """Compares what is open with what should be open. Returns a sorted list of sentences."""
    problems, seen = [], set()
    for rule in app.url_map.iter_rules():
        if rule.endpoint == "static":
            continue
        with app.test_request_context():
            address = url_for(rule.endpoint, **{name: values[name] for name in rule.arguments})
        for method in rule.methods - {"HEAD", "OPTIONS"}:
            door = f"{method} {rule.rule}"
            seen.add(door)
            if door not in table:
                problems.append(f"{door}: not in the table")
                continue
            for role in ROLES:
                got, want = gets_in(client_for(role).open(address, method=method)), role in table[door]
                if got and not want:
                    problems.append(f"{door}: open for {role}")
                elif want and not got:
                    problems.append(f"{door}: closed for {role}")
    problems += [f"{door}: does not exist" for door in table if door not in seen]
    return sorted(problems)
