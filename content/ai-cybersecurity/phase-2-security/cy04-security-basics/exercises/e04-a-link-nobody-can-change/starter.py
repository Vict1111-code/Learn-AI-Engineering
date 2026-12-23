import hashlib


def make_link(note_id, until, key):
    tag = hashlib.sha256(f"{note_id}{until}".encode()).hexdigest()
    return f"/share/{note_id}/{until}/{tag}"


def open_link(link, now, key):
    _, _, note_id, until, tag = link.split("/")
    if now <= int(until):
        return int(note_id)
    return None
