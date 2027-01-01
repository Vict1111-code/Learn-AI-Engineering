from solution import fit, load, save, skew, transform

TRAIN = [
    {"value": 12000, "km": 4.0, "zone": "Ikeja"},
    {"value": 30000, "km": None, "zone": "Lekki"},
    {"value": 18000, "km": 10.0, "zone": "Ikeja"},
    {"value": 20000, "km": 7.0, "zone": "Yaba"},
]


def stats():
    return fit(TRAIN, ["value", "km"], ["zone"])


def test_fit_learns_from_present_values():
    s = stats()
    assert s["numeric"]["value"]["mean"] == 20000
    assert round(s["numeric"]["value"]["std"], 3) == 6480.741
    assert s["numeric"]["km"]["mean"] == 7.0
    assert round(s["numeric"]["km"]["std"], 4) == 2.4495
    assert s["categorical"]["zone"] == ["Ikeja", "Lekki", "Yaba"]


def test_constant_column_does_not_divide_by_zero():
    s = fit([{"x": 5}, {"x": 5}], ["x"], [])
    assert s["numeric"]["x"] == {"mean": 5.0, "std": 1.0}
    assert transform({"x": 7}, s) == [2.0]


def test_transform_uses_training_numbers():
    s = stats()
    assert transform({"value": 20000, "km": 7.0, "zone": "Lekki"}, s) == [0.0, 0.0, 0.0, 1.0, 0.0]
    assert transform({"value": 26480.741, "km": None, "zone": "Yaba"}, s) == [0.0, 1.0, 0.0, 0.0, 1.0]
    assert transform({"value": 12000, "zone": "Ikeja"}, s)[:2] == [0.0, -1.234427]


def test_unknown_or_missing_category_is_all_zeros():
    s = stats()
    assert transform({"value": 20000, "km": 7.0, "zone": "Ajah"}, s)[2:] == [0.0, 0.0, 0.0]
    assert transform({"value": 20000, "km": 7.0}, s)[2:] == [0.0, 0.0, 0.0]


def test_save_and_load_give_the_same_vectors():
    s = stats()
    text = save(s)
    assert isinstance(text, str) and text == save(load(text))
    row = {"value": 15000, "km": 3.5, "zone": "Yaba"}
    assert transform(row, load(text)) == transform(row, s)


def test_skew():
    s = stats()
    serving = [{"value": 33000, "km": 7.0, "zone": "Ajah"}, {"value": 33000, "km": None, "zone": "Ikeja"},
               {"value": 33000, "km": 9.45, "zone": None}, {"value": 33000, "km": 4.55, "zone": "Lekki"}]
    assert skew(s, serving) == {"value": 2.006, "km": 0.0, "unseen": {"zone": 0.5}}
    assert skew(s, [{"zone": "Yaba"}]) == {"value": None, "km": None, "unseen": {"zone": 0.0}}
