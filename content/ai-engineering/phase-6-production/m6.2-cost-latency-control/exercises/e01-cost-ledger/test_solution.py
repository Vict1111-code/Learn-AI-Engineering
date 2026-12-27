from solution import ledger, request_cost, top_spenders

PRICES = {"large": {"input": 3.0, "cached_input": 0.3, "output": 15.0},
          "small": {"input": 0.25, "cached_input": 0.025, "output": 1.25}}


def u(model="large", i=1000, c=0, o=200, batch=False, **extra):
    return {"model": model, "input_tokens": i, "cached_input_tokens": c, "output_tokens": o, "batch": batch, **extra}


def test_request_cost():
    assert request_cost(u(), PRICES) == 0.006            # 1000*3 + 200*15 = 6000 per million
    assert request_cost(u(c=900), PRICES) == 0.00357     # 100*3 + 900*0.3 + 200*15
    assert request_cost(u("small"), PRICES) == 0.0005
    assert request_cost(u(batch=True), PRICES) == 0.003


def test_ledger():
    records = [
        u(tenant="kora", route="faq", success=True),
        u("small", tenant="kora", route="faq", success=False),
        u(o=1000, tenant="lumen", route="refund", success=True),
        u(c=900, tenant="lumen", route="faq", success=True),
    ]
    L = ledger(records, PRICES)
    assert L["total"] == 0.02807
    assert L["by_tenant"] == {"kora": 0.0065, "lumen": 0.02157}
    assert L["by_route"] == {"faq": 0.01007, "refund": 0.018}
    assert L["cost_per_success"] == 0.009357
    assert ledger([u(tenant="a", route="r", success=False)], PRICES)["cost_per_success"] is None


def test_top_spenders():
    assert top_spenders({"a": 1.0, "b": 3.0, "c": 3.0, "d": 0.5}, 3) == [("b", 3.0), ("c", 3.0), ("a", 1.0)]
    assert top_spenders({}, 2) == []
