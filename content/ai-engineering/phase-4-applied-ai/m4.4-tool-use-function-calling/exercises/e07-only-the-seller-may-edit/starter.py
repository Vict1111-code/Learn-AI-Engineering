class ListingTools:
    PERMITTED = ("title", "price", "condition", "description")

    def __init__(self, listings, session_user):
        self.listings = listings
        self.session_user = session_user
        self.log = []

    def update_listing(self, args):
        listing = self.listings[args["listing_id"]]
        listing.update(args.get("changes", {}))
        return {"ok": True, "listing": dict(listing)}

    def delete_listing(self, args):
        self.listings[args["listing_id"]]["deleted"] = True
        return {"ok": True, "deleted": args["listing_id"]}
