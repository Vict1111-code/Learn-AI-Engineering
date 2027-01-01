from solution import STOP_WORDS, bag_of_words, build_prompt, overlap, pick

POLICY = [
    {"id": "P1", "text": "Claims must be made within 30 days of delivery.", "tokens": 12},
    {"id": "P2", "text": "Damaged items: send a photo of the item and of the receipt.", "tokens": 14},
    {"id": "P3", "text": "The excess is 2,000 naira per claim. Limits in section 4 apply.", "tokens": 15},
    {"id": "P4", "text": "Section 4. Limits: electronics up to 150,000 naira; other items up to 50,000 naira.", "tokens": 20},
    {"id": "P5", "text": "Refunds are paid to the card or account used for the order, never to a new account.", "tokens": 18},
]


def test_bag_of_words():
    assert {"the", "what", "with"} <= STOP_WORDS
    assert bag_of_words("The photo, the PHOTO and the receipt!") == {"photo": 2, "receipt": 1}
    assert bag_of_words("Limits: 150,000 naira") == {"limits": 1, "150": 1, "000": 1, "naira": 1}
    assert bag_of_words("") == {}


def test_overlap_counts_distinct_words():
    assert overlap("photo photo receipt", "a photo of the receipt and a photo") == 2
    assert overlap("What is the excess?", POLICY[2]["text"]) == 1
    assert overlap("the and of", "the and of") == 0


def test_pick_ranks_but_returns_reading_order():
    q = "What are the limits for electronics, and is there an excess per claim?"
    # P3 shares excess, per, claim, limits (4); P4 shares limits, electronics (2); "claims" in P1 is another word
    assert overlap(q, POLICY[2]["text"]) == 4 and overlap(q, POLICY[3]["text"]) == 2 and overlap(q, POLICY[0]["text"]) == 0
    assert pick(q, POLICY, budget=40) == ["P3", "P4"]


def test_a_passage_that_does_not_fit_is_skipped_not_the_end():
    q = "limits electronics excess naira"
    # P3 and P4 both share 3 words; P3 comes first. With 16 tokens, P4 (20) no longer fits.
    assert pick(q, POLICY, budget=16) == ["P3"]
    assert pick(q, POLICY, budget=35) == ["P3", "P4"]
    best_is_big = "limits electronics naira 150"                   # P4 shares 4 words, P3 shares 2
    assert pick(best_is_big, POLICY, budget=16) == ["P3"]          # P4 is skipped, the search goes on


def test_ties_keep_list_order_and_zero_is_never_kept():
    q = "account photo"
    assert pick(q, POLICY, budget=14) == ["P2"]                    # P2 and P5 tie at 1; P2 is first
    assert pick(q, POLICY, budget=100) == ["P2", "P5"]
    assert pick("weather tomorrow", POLICY, budget=100) == []


def test_build_prompt():
    q = "Can the refund go to a new account?"
    assert build_prompt(q, POLICY, budget=18) == (
        '<document id="P5">\n'
        "Refunds are paid to the card or account used for the order, never to a new account.\n"
        "</document>\n"
        "Question: Can the refund go to a new account?"
    )
    assert build_prompt("weather", POLICY, budget=100) == "Question: weather"
