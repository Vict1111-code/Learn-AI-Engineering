def copy_matching(source, target, word):
    """Copy the lines of source that contain word to a new file. Returns how many, or None if there is no source.

    To find one address, search for it with a space on each side: 203.0.113.9 is also inside 203.0.113.90.
    """
    copied = 0
    try:
        f = open(source, encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return None
    with f, open(target, "x", encoding="utf-8") as out:
        for line in f:
            if word in line:
                out.write(line)
                copied += 1
    return copied
