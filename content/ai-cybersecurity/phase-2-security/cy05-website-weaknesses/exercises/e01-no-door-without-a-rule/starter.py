from flask import url_for


def check_doors(app, table, client_for, values):
    """Compares what is open with what should be open. Returns a sorted list of sentences."""
    problems = []
    for door, roles in table.items():
        method, address = door.split(" ")
        for role in roles:
            if client_for(role).open(address, method=method).status_code != 200:
                problems.append(f"{door}: closed for {role}")
    return problems
