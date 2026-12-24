import math


def gains(rows):
    return [(family, size, round(cot - standard, 1)) for family, size, standard, cot in rows]


def first_size_that_helps(rows, family, margin=0.0):
    for f, size, standard, cot in rows:
        if f == family and cot - standard > margin:
            return size
    return None


def standard_error(accuracy, n):
    p = accuracy / 100
    return 100 * math.sqrt(p * (1 - p) / n)


def difference_is_clear(a, b, n=1319):
    return abs(a - b) > 2 * math.sqrt(standard_error(a, n) ** 2 + standard_error(b, n) ** 2)


def absolute_and_relative(standard, cot):
    return round(cot - standard, 2), round(cot / standard, 2)
