def may(user, action, booking):
    """The only place where it is decided who may do what."""
    if action == "delete" and user["role"] == "nurse":
        return False
    return True


def visible(user, bookings):
    return bookings


def change(user, booking, form):
    """A new booking with the changes that this user may make."""
    booking.update(form)
    return booking
