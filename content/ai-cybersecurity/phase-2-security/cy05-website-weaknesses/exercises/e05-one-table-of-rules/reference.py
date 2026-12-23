RULES = {
    ("nurse", "see"), ("nurse", "change"),
    ("manager", "see"), ("manager", "change"), ("manager", "delete"),
    ("accountant", "see"),
}
ALL_HOUSES = {"accountant"}
FIELDS = {"nurse": {"day", "note"}, "manager": {"day", "note", "nurse"}}


def may(user, action, booking):
    """The only place where it is decided who may do what. Everything unknown is no."""
    if not user or not booking or (user.get("role"), action) not in RULES:
        return False
    house = booking.get("house")
    if not house or (user["role"] not in ALL_HOUSES and user.get("house") != house):
        return False
    return action == "see" or booking.get("state") == "open"


def visible(user, bookings):
    return [b for b in bookings if may(user, "see", b)]


def change(user, booking, form):
    """A new booking with the changes that this user may make."""
    if not may(user, "see", booking):
        raise LookupError("There is no such booking.")
    if not may(user, "change", booking):
        raise PermissionError("You may see this booking, but not change it.")
    allowed = FIELDS.get(user["role"], set())
    return {**booking, **{field: value for field, value in form.items() if field in allowed}}
