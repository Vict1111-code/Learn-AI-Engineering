IDENTITY_KEYS = ("user_id", "seller", "as_user")
CONDITIONS = {"new", "used", "refurbished"}


def _valid(field, value):
    if field == "title":
        return isinstance(value, str) and 3 <= len(value.strip()) <= 80
    if field == "price":
        return isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= 10_000_000
    if field == "condition":
        return value in CONDITIONS
    if field == "description":
        return isinstance(value, str) and len(value) <= 1000
    return False


class ListingTools:
    PERMITTED = ("title", "price", "condition", "description")

    def __init__(self, listings, session_user):
        self.listings = listings
        self.session_user = session_user
        self.log = []

    def _finish(self, tool, listing_id, result):
        self.log.append((self.session_user, tool, listing_id, "ok" if result["ok"] else result["error"]))
        return result

    def _common(self, args):
        if any(k in args for k in IDENTITY_KEYS):
            return None, "the user comes from the sign-in, not from arguments"
        lid = args.get("listing_id")
        listing = self.listings.get(lid) if isinstance(lid, str) else None
        if listing is None or listing.get("deleted"):
            return None, "no such listing"
        if listing["seller"] != self.session_user:
            return None, "only the seller can change this listing"
        return listing, None

    def update_listing(self, args):
        lid = args.get("listing_id") if isinstance(args.get("listing_id"), str) else None
        listing, error = self._common(args)
        if error:
            return self._finish("update_listing", lid, {"ok": False, "error": error})
        changes = args.get("changes")
        if not isinstance(changes, dict) or not changes:
            return self._finish("update_listing", lid, {"ok": False, "error": "nothing to change"})
        unknown = sorted(k for k in changes if k not in self.PERMITTED)
        if unknown:
            return self._finish("update_listing", lid, {"ok": False, "error": "not permitted: " + ", ".join(unknown)})
        for field in self.PERMITTED:
            if field in changes and not _valid(field, changes[field]):
                return self._finish("update_listing", lid, {"ok": False, "error": "bad value for " + field})
        for field, value in changes.items():
            listing[field] = value.strip() if field == "title" else value
        return self._finish("update_listing", lid, {"ok": True, "listing": dict(listing)})

    def delete_listing(self, args):
        lid = args.get("listing_id") if isinstance(args.get("listing_id"), str) else None
        listing, error = self._common(args)
        if error:
            return self._finish("delete_listing", lid, {"ok": False, "error": error})
        listing["deleted"] = True
        return self._finish("delete_listing", lid, {"ok": True, "deleted": lid})
