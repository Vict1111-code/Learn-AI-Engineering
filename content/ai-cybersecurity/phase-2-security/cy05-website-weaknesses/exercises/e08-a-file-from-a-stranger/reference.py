import re
import secrets

BEGINNINGS = {"png": bytes.fromhex("89504e470d0a1a0a"), "jpg": bytes.fromhex("ffd8ff"), "pdf": b"%PDF-"}
LARGEST = 2_000_000


def kind(data):
    """What is it really?"""
    return next((name for name, beginning in BEGINNINGS.items() if data.startswith(beginning)), None)


def readable(name):
    """The visitor's name for the file. Only for people to read, never for a path."""
    last = name.replace("\\", "/").split("/")[-1]
    return "".join(c if c.isprintable() else "_" for c in last)[:100].strip() or "file"


def save(data, original_name, folder):
    """Saves an upload, and returns the stored name and the name to show."""
    if len(data) > LARGEST:
        raise ValueError("The file is too large. At most 2 MB, please.")
    what = kind(data)
    if what is None:
        raise ValueError("Please send a picture (PNG or JPEG) or a PDF.")
    stored = f"{secrets.token_hex(16)}.{what}"
    with open(folder / stored, "xb") as f:                  # x: never replace a file
        f.write(data)
    return stored, readable(original_name)


def find(stored, folder):
    """The file with this stored name, or None."""
    if not re.fullmatch(r"[0-9a-f]{32}\.(png|jpg|pdf)", stored):
        return None
    path = folder / stored
    return path if path.is_file() else None
