"""Who is trying to get in? Reads a Linux login log and prints a report.

Use:  python3 logreader.py <log file> [report.csv]
"""
import csv
import sys

LIMIT = 5


def read_line(line):
    """What happened in this line? A dictionary, or None if it is not a login line."""
    if "Failed password for " in line:
        result = "failed"
    elif "Accepted password for " in line:
        result = "accepted"
    else:
        return None
    parts = line.split("password for ", 1)[1].rsplit(" from ", 1)    # the last " from ": the attacker chooses the username
    if len(parts) != 2:
        return None
    user, words = parts[0], parts[1].split()
    if len(words) < 2 or words[1] != "port":
        return None
    return {"result": result, "user": user.removeprefix("invalid user "), "address": words[0], "time": line.split()[2]}


def summarise(events, limit=LIMIT):
    result = {}
    for event in events:
        entry = result.setdefault(event["address"], {"failed": 0, "got_in": False, "first": None, "last": None})
        if event["result"] == "failed":
            entry["failed"] += 1
            entry["first"] = entry["first"] or event["time"]
            entry["last"] = event["time"]
        elif entry["failed"] >= limit:
            entry["got_in"] = True
    return result


def verdict(failed, got_in, limit=LIMIT):
    if failed >= limit and got_in:
        return "ACT NOW"
    return "WATCH" if failed >= limit else "ok"


def seconds(time):
    hours, minutes, rest = time.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + int(rest)


def duration(total):
    hours, minutes, rest = total // 3600, total % 3600 // 60, total % 60
    if hours:
        return f"{hours} h {minutes} min {rest} s"
    return f"{minutes} min {rest} s" if minutes else f"{rest} s"


def most_tried(events):
    counts = {}
    for event in events:
        if event["result"] == "failed":
            counts[event["user"]] = counts.get(event["user"], 0) + 1
    return min(counts.items(), key=lambda pair: (-pair[1], pair[0]))


def table(summary):
    rows = [(address, e["failed"], "yes" if e["got_in"] else "no", verdict(e["failed"], e["got_in"]))
            for address, e in summary.items() if e["failed"]]
    return sorted(rows, key=lambda row: (-row[1], row[0]))


def read_log(filename):
    """The number of lines, and the login events in them. Reads one line at a time."""
    count, events = 0, []
    with open(filename, encoding="utf-8", errors="replace") as f:
        for line in f:
            count += 1
            event = read_line(line)
            if event:
                events.append(event)
    return count, events


def show(filename, count, events, summary, rows):
    print(f"LOG REPORT: {filename}")
    print(f"Lines read: {count}")
    print(f"Other lines: {count - len(events)}")
    print(f"Failed logins: {sum(row[1] for row in rows)}")
    if not rows:
        print("Nobody failed to log in.")
        return
    user, times = most_tried(events)
    top = summary[rows[0][0]]
    print(f"Most tried account: {user} ({times})")
    print(f"Busiest address was active for: {duration(seconds(top['last']) - seconds(top['first']))}")
    print()
    print(f"{'ADDRESS':<18}{'FAILED':>6}  {'GOT IN':<8}VERDICT")
    for address, failed, got_in, word in rows:
        print(f"{address:<18}{failed:>6}  {got_in:<8}{word}")


def save(filename, rows):
    with open(filename, "x", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["address", "failed", "got_in", "verdict"])
        writer.writerows(rows)


def main(arguments):
    if len(arguments) not in (1, 2):
        sys.exit("Use: python3 logreader.py <log file> [report.csv]")
    try:
        count, events = read_log(arguments[0])
    except FileNotFoundError:
        sys.exit(f"I cannot find '{arguments[0]}'. Check the name, and that you are in the right folder.")
    if count == 0:
        sys.exit(f"'{arguments[0]}' is empty. There is nothing to report.")
    if not events:
        sys.exit(f"There are no login lines in '{arguments[0]}'. Is it the right file?")
    summary = summarise(events)
    rows = table(summary)
    show(arguments[0], count, events, summary, rows)
    if len(arguments) == 2:
        try:
            save(arguments[1], rows)
        except FileExistsError:
            sys.exit(f"'{arguments[1]}' already exists. I do not overwrite reports: choose another name.")


if __name__ == "__main__":
    main(sys.argv[1:])
