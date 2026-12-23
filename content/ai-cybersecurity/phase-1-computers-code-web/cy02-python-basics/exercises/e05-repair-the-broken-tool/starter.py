def failed_by_day(lines):
    for line in lines:
        by_day = {}
        words = line.split()
        if "Failed password" in line:
            day = words[0] + words[1]
            by_day[day] = by_day[day] + 1
    return by_day


def worst_day(by_day):
    worst = None
    most = 0
    for day, number in by_day.items():
        if number > most:
            worst = day
    return worts
