def failed_by_day(lines):
    by_day = {}                                      # 1. was inside the loop, so it was emptied for every line
    for line in lines:
        words = line.split()
        if "Failed password" in line:
            day = words[0] + " " + words[1]          # 2. the space between "Jan" and "12" was missing
            by_day[day] = by_day.get(day, 0) + 1     # 3. KeyError for a day that is not in the dictionary yet
    return by_day


def worst_day(by_day):
    worst = None
    most = 0
    for day, number in by_day.items():
        if number > most:
            worst = day
            most = number                            # 4. "most" never changed, so the last day always won
    return worst                                     # 5. NameError: a typing mistake
