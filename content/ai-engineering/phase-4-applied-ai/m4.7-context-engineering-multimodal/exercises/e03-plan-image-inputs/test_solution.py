import pytest
from solution import TIERS, cost, crop, fit, image_tokens, plan


def test_tiers_and_tokens():
    assert TIERS == {"standard": (1568, 1568), "high": (2576, 4784)}
    assert image_tokens(1000, 1000) == 1296
    assert image_tokens(28, 28) == 1 and image_tokens(29, 28) == 2
    assert image_tokens(2000, 1000) == 72 * 36


def test_fit():
    assert fit(1000, 1000, "standard") == (1000, 1000, 1296)
    assert fit(4032, 3024, "standard") == (1270, 952, 1564)
    assert fit(4032, 3024, "high") == (2193, 1645, 4661)
    assert fit(1240, 1754, "standard") == (916, 1295, 1551)
    assert fit(1240, 1754, "high") == (1240, 1754, 2835)
    assert fit(300, 200, "standard") == (300, 200, 88)
    for bad in [(0, 10), (10, 8001)]:
        with pytest.raises(ValueError):
            fit(*bad, "standard")


def test_crop():
    assert crop(4032, 3024, (0, 2500, 4032, 3024)) == (4032, 524)
    assert crop(1000, 800, (-50, -50, 300, 200)) == (300, 200)
    assert crop(1000, 800, (900, 700, 5000, 5000)) == (100, 100)
    with pytest.raises(ValueError):
        crop(1000, 800, (500, 500, 500, 900))
    with pytest.raises(ValueError):
        crop(1000, 800, (1200, 0, 1300, 100))


IMAGES = [
    {"name": "damage", "w": 4032, "h": 3024, "priority": 2},
    {"name": "receipt_total", "w": 3024, "h": 4032, "priority": 1, "crop": (0, 3400, 3024, 4032)},
    {"name": "label", "w": 1200, "h": 800, "priority": 3},
    {"name": "receipt", "w": 3024, "h": 4032, "priority": 1},
]


def test_plan_within_budget():
    r = plan(IMAGES, "standard", budget=4000)
    names = [s["name"] for s in r["sent"]]
    total_crop = fit(*crop(3024, 4032, (0, 3400, 3024, 4032)), "standard")
    # receipt_total 672 and receipt 1564 first (priority 1), then damage 1564; label 1247 no longer fits
    assert names == ["damage", "receipt_total", "receipt"] and r["skipped"] == ["label"]
    assert r["sent"][1] == {"name": "receipt_total", "w": total_crop[0], "h": total_crop[1], "tokens": total_crop[2]}
    assert total_crop == (1568, 328, 672)
    assert r["tokens"] == 672 + 1564 + 1564 <= 4000


def test_plan_skips_big_and_keeps_going():
    r = plan(IMAGES, "standard", budget=2000)
    assert [s["name"] for s in r["sent"]] == ["receipt_total", "label"]
    assert r["skipped"] == ["damage", "receipt"]
    assert r["tokens"] == sum(s["tokens"] for s in r["sent"])


def test_plan_everything():
    r = plan(IMAGES, "high", budget=100000)
    assert [s["name"] for s in r["sent"]] == ["damage", "receipt_total", "label", "receipt"] and r["skipped"] == []


def test_cost():
    assert cost(1_296_000, 1.0) == 1.296
    assert cost(1564, 3.0) == 0.004692
