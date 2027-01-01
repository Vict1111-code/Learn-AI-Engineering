import pytest
from solution import check_head, summary, total_params

STAY = [(8, "relu"), (4, "relu"), (1, "linear")]              # days in hospital
DEPT = [(16, "relu"), (8, "relu"), (5, "softmax")]             # five departments


def test_summary_rows():
    rows = summary(6, STAY)
    assert [r["name"] for r in rows] == ["dense_1", "dense_2", "dense_3"]
    assert [r["params"] for r in rows] == [6 * 8 + 8, 8 * 4 + 4, 4 * 1 + 1]
    assert rows[0]["units"] == 8 and rows[2]["activation"] == "linear"


def test_totals():
    assert total_params(6, STAY) == 56 + 36 + 5
    assert total_params(5, DEPT) == (5 * 16 + 16) + (16 * 8 + 8) + (8 * 5 + 5)
    assert isinstance(total_params(5, DEPT), int)
    assert total_params(3, []) == 0


def test_bad_sizes():
    with pytest.raises(ValueError):
        summary(0, STAY)
    with pytest.raises(ValueError):
        summary(4, [(8, "relu"), (0, "relu")])


def test_good_heads_have_no_problems():
    assert check_head(STAY, "regression") == []
    assert check_head([(10, "relu"), (1, "sigmoid")], "binary") == []
    assert check_head(DEPT, "multiclass", n_classes=5) == []


def test_wrong_heads_are_named():
    assert check_head([(8, "relu"), (1, "sigmoid")], "regression") == ["expected linear, found sigmoid"]
    assert check_head([(8, "relu"), (5, "sigmoid")], "multiclass", 5) == ["expected softmax, found sigmoid"]
    assert check_head([(8, "relu"), (1, "sigmoid")], "multiclass", 5) == [
        "expected 5 units, found 1", "expected softmax, found sigmoid"]
    assert check_head([(2, "softmax")], "binary") == ["expected 1 units, found 2", "expected sigmoid, found softmax"]


def test_bad_task():
    with pytest.raises(ValueError):
        check_head(STAY, "ranking")
    with pytest.raises(ValueError):
        check_head(DEPT, "multiclass")
    with pytest.raises(ValueError):
        check_head(DEPT, "multiclass", n_classes=2)
