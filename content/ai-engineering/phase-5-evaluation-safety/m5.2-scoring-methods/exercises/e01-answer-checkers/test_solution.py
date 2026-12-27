import re

from solution import exact, failed_checks, normalise, numbers, numbers_match, token_f1


def test_normalise():
    assert normalise("The Ikeja store.") == "ikeja store"
    assert normalise("N2,500.50") == "n2500.50"
    assert normalise("  Call   us, please!  ") == "call us please"
    assert normalise("An order... a day") == "order day"


def test_exact():
    assert exact("The Ikeja store.", "ikeja store")
    assert exact("N25,000", "n25000")
    assert not exact("Ikeja store", "Lekki store")


def test_token_f1():
    assert token_f1("Refunds take 7 to 10 working days", "7 to 10 working days") == 0.833
    assert token_f1("Refunds take 3 to 5 days", "7 to 10 working days") == 0.364
    assert token_f1("refund in 7 days", "7 days") == 0.667
    assert token_f1("hello", "goodbye") == 0.0
    assert token_f1("", "x") == 0.0
    assert token_f1("days days 7", "7 days") == 0.8


def test_numbers():
    assert numbers("7 to 10 days") == [7.0, 10.0]
    assert numbers("It costs N2,500.50 today.") == [2500.5]
    assert numbers("no numbers here") == []


def test_numbers_match():
    assert numbers_match("Refunds take 7 to 10 working days.", "7 to 10 working days")
    assert not numbers_match("Refunds take 3 to 5 days", "7 to 10 working days")
    assert not numbers_match("7 to 10 days, or 30 days for fridges", "7 to 10 days")
    assert not numbers_match("between 7 and 10", "7 to 10 days or 14 for imports")
    assert numbers_match("about 0.333 of the cost", "0.3333 of the cost", rel_tol=0.01)
    assert not numbers_match("about 0.333 of the cost", "0.3333 of the cost")
    assert numbers_match("yes you can", "yes")
    assert not numbers_match("yes, 2 of them", "yes")


def test_failed_checks():
    checks = {
        "no_invented_phone": lambda a: all(p == "0700 000 5672" for p in re.findall(r"0\d{3} \d{3} \d{4}", a)),
        "not_empty": lambda a: bool(a.strip()),
        "no_promise": lambda a: "by friday" not in a.lower(),
    }
    assert failed_checks("Call 0700 000 5672.", checks) == []
    assert failed_checks("Call 0803 555 1234, done by Friday.", checks) == ["no_invented_phone", "no_promise"]
    assert failed_checks("   ", checks) == ["not_empty"]
