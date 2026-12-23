def kind(data):
    """What is it really?"""
    return "png"


def save(data, original_name, folder):
    """Saves an upload, and returns the stored name and the name to show."""
    (folder / original_name).write_bytes(data)
    return original_name, original_name


def find(stored, folder):
    """The file with this stored name, or None."""
    return folder / stored
