def chunk(text, size, overlap):
    """Split text into overlapping word-chunks."""
    words = text.split()
    return [" ".join(words[i:i + size]) for i in range(0, len(words), size)]   # TODO: step must use overlap
