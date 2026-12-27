def chunk(text, size, overlap):
    """Split text into overlapping word-chunks."""
    words = text.split()
    if not words:
        return []
    step = size - overlap
    return [" ".join(words[i:i + size]) for i in range(0, len(words), step)]
