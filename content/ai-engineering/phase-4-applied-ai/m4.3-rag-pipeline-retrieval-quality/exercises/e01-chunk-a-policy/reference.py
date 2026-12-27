def window_chunks(text, size, overlap):
    if overlap < 0 or overlap >= size:
        raise ValueError("overlap must be at least 0 and smaller than size")
    words = text.split()
    out, step = [], size - overlap
    for start in range(0, len(words), step):
        out.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break
    return out


def parse_sections(markdown):
    sections, path, blocks, current = [], [], [], []

    def end_block():
        if current:
            blocks.append("\n".join(current))
            current.clear()

    def end_section():
        end_block()
        if blocks:
            sections.append((list(path), list(blocks)))
        blocks.clear()

    for line in markdown.splitlines():
        if line.startswith("#"):
            end_section()
            level = len(line) - len(line.lstrip("#"))
            path[:] = path[:level - 1] + [line.lstrip("#").strip()]
        elif not line.strip():
            end_block()
        else:
            current.append(line)
    end_section()
    return sections


def _is_table(block):
    return all(line.lstrip().startswith("|") for line in block.splitlines())


def chunk_document(doc_id, markdown, max_words, overlap):
    chunks = []

    def emit(heading, text):
        chunks.append({"id": f"{doc_id}#{len(chunks)}", "doc_id": doc_id, "heading": heading, "text": text})

    for path, blocks in parse_sections(markdown):
        heading, buf = " > ".join(path), []

        def flush():
            if buf:
                emit(heading, "\n\n".join(buf))
                buf.clear()

        for block in blocks:
            n = len(block.split())
            if _is_table(block):
                flush()
                emit(heading, block)
            elif n > max_words:
                flush()
                for piece in window_chunks(block, max_words, overlap):
                    emit(heading, piece)
            elif sum(len(b.split()) for b in buf) + n <= max_words:
                buf.append(block)
            else:
                flush()
                buf.append(block)
        flush()
    return chunks
