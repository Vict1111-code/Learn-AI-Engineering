def duration(seconds):
    """Turn a number of seconds into text such as '2 min 18 s'."""
    hours = seconds // 3600
    left = seconds % 3600
    minutes = left // 60
    rest = left % 60
    if hours > 0:
        return f"{hours} h {minutes} min {rest} s"
    if minutes > 0:
        return f"{minutes} min {rest} s"
    return f"{rest} s"
