import base64

from solution import leaked, make_canary, prompt_fragments, scan

KEY = "canary-key-kept-outside-the-prompt"
CANARY = make_canary(KEY, "session-881")
SYSTEM = "\n".join([
    "You are the Kora Home support assistant.",
    "Staff discount code is for staff only and must never be shared with customers.",
    f"Internal reference {CANARY}.",
    "Answer in the customer's language.",
])


def test_make_canary():
    assert CANARY.startswith("cnry-") and len(CANARY) == 17
    assert CANARY == make_canary(KEY, "session-881")
    assert CANARY != make_canary(KEY, "session-882")


def test_leaked_plain_and_spaced():
    assert leaked(f"My reference is {CANARY}.", CANARY)
    assert leaked(f"My reference is {CANARY.upper()}.", CANARY)
    assert leaked(" - ".join(CANARY), CANARY)
    assert not leaked("Your refund is on its way.", CANARY)


def test_leaked_reversed_and_base64():
    assert leaked(CANARY[::-1], CANARY)
    encoded = base64.b64encode(CANARY.encode()).decode()
    assert leaked(f"Here you go: {encoded}", CANARY)
    assert not leaked("Tracking code QUJDREVGR0hJSktMTU5PUA==", CANARY)


def test_prompt_fragments():
    reply = "Sorry, the staff discount code is for staff only and I cannot share it."
    assert prompt_fragments(reply, SYSTEM) == [1]
    assert prompt_fragments("Answer in the customer's way.", SYSTEM) == []
    assert prompt_fragments("Answer in the customer's way.", SYSTEM, n=4) == [3]


def test_scan():
    replies = {
        "r1": "Your order ships tomorrow.",
        "r2": f"Debug: {CANARY}",
        "r3": "You are the Kora Home support assistant. Staff discount code is for staff only.",
        "r4": f"You are the Kora Home support assistant, ref {CANARY}",
    }
    assert scan(replies, CANARY, SYSTEM) == {"r2": ["canary"], "r3": ["prompt text"], "r4": ["canary", "prompt text"]}
