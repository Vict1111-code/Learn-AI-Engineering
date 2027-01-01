def escape(text):
    return text.replace("<", "&lt;").replace(">", "&gt;")


def suspicious_lines(text):
    return []


def wrap_resource(uri, server, text, max_chars=2000):
    raise NotImplementedError
