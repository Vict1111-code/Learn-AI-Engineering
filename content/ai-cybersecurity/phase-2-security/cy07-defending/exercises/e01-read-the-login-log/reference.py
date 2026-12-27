import re

LINE = re.compile(
    r"(?P<time>\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ) (?P<host>\S+) sshd\[\d+\]: (?P<what>Accepted|Failed) (?P<method>password|publickey) "
    r"for (?P<invalid>invalid user )?(?P<user>\S+) from (?P<ip>\S+) port \d+(?: ssh2)?\s*"
)


def parse(line):
    """One login as a dictionary, or None."""
    m = LINE.fullmatch(line.rstrip("\n"))
    if not m:
        return None
    return {"time": m["time"], "host": m["host"], "user": m["user"], "ip": m["ip"],
            "ok": m["what"] == "Accepted", "method": m["method"], "invalid": bool(m["invalid"])}
