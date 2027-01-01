from solution import STOP_WORDS, preprocess, route

KEYWORDS = {
    "late": ["late", "delayed", "waiting", "days"],
    "damaged": ["damaged", "broken", "cracked", "torn"],
    "wrong_item": ["wrong", "different", "colour", "size"],
    "payment": ["charged", "twice", "refund", "debit", "card"],
}


def test_preprocess_cleans_and_stems():
    assert preprocess("My parcel is DELAYED, again!") == ["parcel", "delay", "again"]
    assert preprocess("I didn't get my refunds") == ["didn", "t", "get", "refund"]
    assert preprocess("Two boxes, one bus, waiting.") == ["two", "box", "one", "bus", "wait"]


def test_stemming_keeps_short_words_and_removes_one_ending():
    assert preprocess("was has gas") == ["has", "gas"]          # "was" is a stop word; "ha" would be too short
    assert preprocess("dresses charges") == ["dress", "charg"]     # one ending only, "es" before "s"
    assert preprocess("sing red") == ["sing", "red"]               # "s" + "ing" and "r" + "ed" are too short


def test_stop_words_and_custom_list():
    assert {"the", "my", "and", "not"} <= STOP_WORDS
    assert preprocess("the order and the box", stop_words={"order"}) == ["the", "and", "the", "box"]


def test_clear_tickets_are_routed():
    r = route("I was charged twice on my card, I want a refund", KEYWORDS)
    assert r["category"] == "payment" and r["scores"]["payment"] == 4 and r["scores"]["late"] == 0
    assert route("Parcel delayed for 5 days, still waiting", KEYWORDS)["category"] == "late"
    assert route("The blender came cracked and the lid is broken", KEYWORDS)["category"] == "damaged"


def test_distinct_tokens_are_counted_once():
    r = route("late late late!!", KEYWORDS)
    assert r["scores"]["late"] == 1 and r["category"] == "late"
    assert r["tokens"] == ["late", "late", "late"]


def test_unclear_tickets_go_to_other():
    tie = route("The box was damaged and it came late", KEYWORDS)
    assert tie["category"] == "other" and tie["scores"]["late"] == 1 and tie["scores"]["damaged"] == 1
    assert route("Hello, can you call me back?", KEYWORDS)["category"] == "other"


def test_min_score_and_margin():
    text = "Wrong size, and the colour is different. Also it came late."
    assert route(text, KEYWORDS)["category"] == "wrong_item"                  # 4 against 1
    assert route(text, KEYWORDS, margin=4)["category"] == "other"            # a gap of 3 is not enough
    assert route("late", KEYWORDS, min_score=2)["category"] == "other"
    assert route("late", {"late": ["late"]})["category"] == "late"          # one category: second best is 0
