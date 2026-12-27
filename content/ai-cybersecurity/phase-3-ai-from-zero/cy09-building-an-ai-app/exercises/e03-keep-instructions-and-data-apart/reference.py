def build_prompt(system, user_message, documents):
    """Assemble a prompt with instructions and untrusted data in separate slots."""
    return {"system": system,
            "context": [{"source": "document", "text": d} for d in documents],
            "user": {"source": "user", "text": user_message}}
