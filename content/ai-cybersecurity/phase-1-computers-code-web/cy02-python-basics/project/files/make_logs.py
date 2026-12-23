"""Makes the practice logs for the log reader project. Everything in them is made up.

    python3 make_logs.py        creates main.log, north.log, quiet.log, big.log, empty.log and nologins.log
"""
import random


def line(day, seconds, text, host, pid):
    return f"Jan {day} {seconds // 3600:02}:{seconds // 60 % 60:02}:{seconds % 60:02} {host} sshd[{pid}]: {text}"


def failed(user, address, port):
    return f"Failed password for {user} from {address} port {port} ssh2"


def accepted(user, address, port):
    return f"Accepted password for {user} from {address} port {port} ssh2"


def main_log():
    """An attack that succeeds, one that does not, a patient attacker with many addresses, and normal people."""
    host, rows = "clinic-main", []
    names = ["root", "admin", "backup", "invalid user test", "invalid user oracle", "invalid user x from 192.168.1.20"]
    for i in range(61):
        rows.append((20, 8400 + i * 7, failed(names[i % 6], "203.0.113.61", 50000 + i)))
    rows.append((20, 8836, accepted("backup", "203.0.113.61", 50071)))
    rows += [(20, 8850 + i * 5, failed("root", "203.0.113.61", 50080 + i)) for i in range(2)]
    rows += [(20, 14400 + i * 60, failed("root", "198.51.100.14", 41000 + i)) for i in range(9)]
    rows += [(21, 3600 + i * 901, failed("bello", f"192.0.2.{10 + i * 3}", 42000 + i)) for i in range(26)]
    staff = [("ngozi", "192.168.1.20"), ("bello", "192.168.1.31"), ("chuka", "192.168.1.24")]
    for day in (19, 20, 21, 22):
        for n, (user, address) in enumerate(staff):
            t = 28800 + n * 300 + day
            if (day + n) % 4 == 0:
                rows.append((day, t - 9, failed(user, address, 40000 + n)))
            rows.append((day, t, accepted(user, address, 40010 + n)))
            rows.append((day, t + 30000, "Connection closed by " + address + f" port {40010 + n}"))
    rows += [(22, 33000 + i * 8, failed("ngozi", "192.168.1.20", 40100 + i)) for i in range(5)]      # she forgot the new password
    rows.append((22, 34000, failed("root", "203.0.113.6", 50999)))
    rows.sort(key=lambda r: r[:2])
    out = [line(d, t, text, host, 700 + i) for i, (d, t, text) in enumerate(rows)]
    out.insert(40, "")
    out.insert(90, "Jan 20 02:27:41 clinic-main sshd[790]: Failed password for root fr")                 # the power went off
    out.insert(91, "Jan 20 02:27:43 clinic-main sshd[791]: Failed password for root from 203.0.")
    return out


def north_log():
    host, rows = "clinic-north", []
    rows.append((20, 28800, accepted("amaka", "192.168.5.11", 40100)))
    rows += [(20, 30000 + i * 11, failed("amaka", "192.168.5.11", 40110 + i)) for i in range(7)]         # after a normal login
    rows += [(20, 60 + i * 2, failed("root", "198.51.100.90", 43000 + i)) for i in range(10)]
    rows += [(20, 61 + i * 2, failed("admin", "198.51.100.9", 44000 + i)) for i in range(10)]
    rows += [(21, 7200 + i * 3, failed("invalid user guest", "203.0.113.200", 45000 + i)) for i in range(5)]
    rows.append((21, 7300, accepted("printer", "203.0.113.200", 45100)))
    rows += [(21, 7400 + i, failed("root", "203.0.113.201", 45200 + i)) for i in range(4)]
    rows.append((21, 7500, accepted("root", "203.0.113.201", 45300)))
    rows.sort(key=lambda r: r[:2])
    out = [line(d, t, text, host, 300 + i) for i, (d, t, text) in enumerate(rows)]
    out.insert(5, "Jan 20 00:01:07 clinic-north sshd[305]: error: strange data \udcff\udcfe from client")   # damaged characters
    return out


def quiet_log():
    return [line(23, 28800 + i * 60, accepted("ngozi", "192.168.1.20", 40000 + i), "clinic-main", 900 + i) for i in range(6)]


def big_log():
    r, host, out = random.Random(7), "clinic-main", []
    for i in range(120_000):
        address = f"10.{int(r.random() * 4)}.{int(r.random() * 8)}.{1 + int(r.random() * 200)}"
        text = failed("root", address, 50000) if r.random() < 0.02 else accepted("ngozi", address, 50000)
        out.append(line(24, i * 86399 // 120_000, text, host, 1000 + i))
    return out


def save(name, lines):
    with open(name, "w", encoding="utf-8", errors="surrogateescape", newline="\n") as f:
        f.writelines(x + "\n" for x in lines)


if __name__ == "__main__":
    save("main.log", main_log())
    save("north.log", north_log())
    save("quiet.log", quiet_log())
    save("big.log", big_log())
    save("empty.log", [])
    save("nologins.log", ["Jan 24 01:00:00 clinic-main systemd[1]: Started daily backup."])
    print("Created main.log, north.log, quiet.log, big.log, empty.log and nologins.log (made-up data, safe to share).")
