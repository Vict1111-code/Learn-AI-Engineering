def estimate_tokens(text):
    raise NotImplementedError


def message_cost(message):
    raise NotImplementedError


def check_conversation(messages):
    """A list of (index, code) problems; empty when the conversation is fine."""
    return []


def trim_history(messages, budget):
    raise NotImplementedError
