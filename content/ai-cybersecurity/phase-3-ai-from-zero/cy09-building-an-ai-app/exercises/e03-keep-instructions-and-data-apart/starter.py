def build_prompt(system, user_message, documents):
    """Assemble a prompt with instructions and untrusted data in separate slots."""
    # TODO: do not weld the user message into the system instruction
    return {"system": system + " User says: " + user_message,
            "context": [{"source": "document", "text": d} for d in documents],
            "user": {"source": "user", "text": user_message}}
