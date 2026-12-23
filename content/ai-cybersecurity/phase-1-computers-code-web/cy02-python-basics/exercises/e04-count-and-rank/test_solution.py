from solution import count, rank


def test_count():
    assert count(["b", "a", "b"]) == {"b": 2, "a": 1}


def test_count_nothing():
    assert count([]) == {}


def test_count_does_not_change_the_list():
    items = ["x", "x"]
    count(items)
    assert items == ["x", "x"]


def test_rank_biggest_first():
    assert rank({"a": 1, "b": 9, "c": 4}) == [("b", 9), ("c", 4), ("a", 1)]


def test_numbers_are_compared_as_numbers():
    assert rank({"a": 9, "b": 10, "c": 100})[0] == ("c", 100)


def test_equal_numbers_are_in_alphabetical_order():
    assert rank({"c": 2, "a": 1, "b": 2}) == [("b", 2), ("c", 2), ("a", 1)]


def test_top():
    many = {f"host{n:02}": n for n in range(1, 21)}
    assert len(rank(many)) == 10
    assert rank(many, top=2) == [("host20", 20), ("host19", 19)]


def test_together():
    log = ["203.0.113.9"] * 3 + ["192.168.1.20"]
    assert rank(count(log), top=1) == [("203.0.113.9", 3)]
