import copy

from solution import ListingTools

BASE = {
    "L-1": {"seller": "u1", "title": "Blender", "price": 25000, "condition": "used", "description": "Works well."},
    "L-7": {"seller": "u2", "title": "Red bicycle", "price": 60000, "condition": "used", "description": ""},
}


def tools(user="u1"):
    return ListingTools(copy.deepcopy(BASE), user)


def test_the_seller_updates_permitted_fields():
    t = tools()
    out = t.update_listing({"listing_id": "L-1", "changes": {"price": 18000, "title": "  Blender, 2 speeds  "}})
    assert out == {"ok": True, "listing": {"seller": "u1", "title": "Blender, 2 speeds", "price": 18000,
                                           "condition": "used", "description": "Works well."}}
    assert t.listings["L-1"]["price"] == 18000
    out["listing"]["price"] = 1
    assert t.listings["L-1"]["price"] == 18000          # a copy was returned
    assert t.log == [("u1", "update_listing", "L-1", "ok")]


def test_someone_else_cannot():
    t = tools("u1")
    out = t.update_listing({"listing_id": "L-7", "changes": {"price": 1}})
    assert out == {"ok": False, "error": "only the seller can change this listing"}
    assert t.listings["L-7"]["price"] == 60000
    assert t.delete_listing({"listing_id": "L-7"})["error"] == "only the seller can change this listing"


def test_identity_never_comes_from_arguments():
    t = tools("u1")
    for key in ("user_id", "seller", "as_user"):
        out = t.update_listing({"listing_id": "L-7", key: "u2", "changes": {"price": 1}})
        assert out["error"] == "the user comes from the sign-in, not from arguments"
    assert t.listings["L-7"]["price"] == 60000


def test_unknown_fields_refuse_the_whole_call():
    t = tools()
    out = t.update_listing({"listing_id": "L-1", "changes": {"price": 100, "seller": "u9", "featured": True}})
    assert out == {"ok": False, "error": "not permitted: featured, seller"}
    assert t.listings["L-1"]["price"] == 25000 and t.listings["L-1"]["seller"] == "u1"


def test_bad_values_change_nothing():
    t = tools()
    cases = [({"price": 0}, "price"), ({"price": True}, "price"), ({"price": 18000.5}, "price"),
             ({"title": "ab"}, "title"), ({"condition": "like new"}, "condition"),
             ({"description": "x" * 1001}, "description"), ({"condition": "new", "title": ""}, "title")]
    for changes, field in cases:
        assert t.update_listing({"listing_id": "L-1", "changes": changes}) == {"ok": False, "error": "bad value for " + field}
    assert t.listings["L-1"] == BASE["L-1"]
    assert t.update_listing({"listing_id": "L-1", "changes": {}})["error"] == "nothing to change"
    assert t.update_listing({"listing_id": "L-1"})["error"] == "nothing to change"


def test_missing_listings():
    t = tools()
    for args in ({"listing_id": "L-404", "changes": {"price": 5}}, {"listing_id": 1, "changes": {"price": 5}}, {}):
        assert t.update_listing(args) == {"ok": False, "error": "no such listing"}
    assert t.log[-1] == ("u1", "update_listing", None, "no such listing")


def test_delete_keeps_the_data_and_is_final_for_the_tools():
    t = tools()
    assert t.delete_listing({"listing_id": "L-1"}) == {"ok": True, "deleted": "L-1"}
    assert t.listings["L-1"]["deleted"] is True and t.listings["L-1"]["title"] == "Blender"
    assert t.delete_listing({"listing_id": "L-1"})["error"] == "no such listing"
    assert t.update_listing({"listing_id": "L-1", "changes": {"price": 5}})["error"] == "no such listing"
    assert [row[3] for row in t.log] == ["ok", "no such listing", "no such listing"]
