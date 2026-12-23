import hashlib
import hmac


def tag_for(note_id, until, key):
    return hmac.new(key, f"{note_id}/{until}".encode(), hashlib.sha256).hexdigest()


def make_link(note_id, until, key):
    return f"/share/{note_id}/{until}/{tag_for(note_id, until, key)}"


def open_link(link, now, key):
    parts = link.split("/")
    if len(parts) != 5 or parts[0] != "" or parts[1] != "share":
        return None
    note_id, until, tag = parts[2:]
    try:
        genuine = hmac.compare_digest(tag_for(note_id, until, key).encode(), tag.encode())
    except UnicodeEncodeError:                          # half a character, which cannot be written as bytes
        return None
    if not genuine or now > int(until):                 # the numbers are only believed after the signature
        return None
    return int(note_id)
