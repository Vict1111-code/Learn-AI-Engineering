import numpy as np
import pytest
from solution import article_score, cosine, flag_articles, sentence_vector, split_sentences

# A made-up 3-number "embedding": [environmental harm, money, sport]. Real vectors have hundreds of numbers.
WV = {
    "spill": [1.0, 0.0, 0.0], "oil": [0.8, 0.3, 0.0], "river": [0.6, 0.0, 0.2], "pollution": [1.0, 0.1, 0.0],
    "leak": [0.9, 0.0, 0.0], "fish": [0.5, 0.1, 0.3], "profit": [0.0, 1.0, 0.0], "shares": [0.0, 0.9, 0.0],
    "match": [0.0, 0.1, 1.0], "sponsor": [0.0, 0.6, 0.7], "quarter": [0.0, 0.7, 0.2],
}
CLIENTS = ["Delta Pipes", "Bonny Marine"]
WORDS = ["spill", "pollution", "leak", "unknownword"]

ARTICLES = [
    {"id": "a1", "headline": "Delta Pipes reports record profit.", "body": "Shares rose after the quarter. Delta Pipes thanked staff."},
    {"id": "a2", "headline": "Oil spill reported near Bonny.", "body": "Fishermen say oil reached the river. Bonny Marine denies any leak from its vessels."},
    {"id": "a3", "headline": "Local match report.", "body": "Bonny Marine will sponsor the match again."},
    {"id": "a4", "headline": "River pollution worries villagers.", "body": "No company was named."},
    {"id": "a5", "headline": "Delta Pipes: oil leak at depot!", "body": "A small fire followed."},
]


def test_sentence_vector_averages_known_words():
    v = sentence_vector("Oil in the RIVER", WV)
    assert np.allclose(v, [0.7, 0.15, 0.1])
    assert sentence_vector("nothing known here", WV) is None


def test_split_and_cosine():
    assert split_sentences(" One. Two! Three? Four ") == ["One.", "Two!", "Three?", "Four"]
    assert split_sentences("") == []
    assert cosine(np.array([1.0, 0.0]), np.array([0.0, 2.0])) == 0.0
    assert cosine(np.array([0.0, 0.0]), np.array([1.0, 1.0])) == 0.0
    assert cosine(np.array([2.0, 0.0]), np.array([3.0, 0.0])) == pytest.approx(1.0)


def test_only_sentences_that_name_a_client_count():
    score, sentence = article_score(ARTICLES[3], CLIENTS, WORDS, WV)
    assert (score, sentence) == (0.0, None)         # pollution, but no client named
    score, sentence = article_score(ARTICLES[1], CLIENTS, WORDS, WV)
    assert sentence == "Bonny Marine denies any leak from its vessels."
    assert score == pytest.approx(1.0)


def test_headline_sentences_count_too():
    score, sentence = article_score(ARTICLES[4], CLIENTS, WORDS, WV)
    assert sentence == "Delta Pipes: oil leak at depot!"
    assert score == pytest.approx(0.9972, abs=1e-4)


def test_money_news_scores_low():
    score, sentence = article_score(ARTICLES[0], CLIENTS, WORDS, WV)
    assert sentence == "Delta Pipes reports record profit." and score == pytest.approx(0.0995, abs=1e-4)


def test_flag_articles():
    out = flag_articles(ARTICLES, CLIENTS, WORDS, WV, top_n=2, threshold=0.5)
    assert [r["id"] for r in out] == ["a2", "a5"]
    assert out[0] == {"id": "a2", "score": 1.0, "sentence": "Bonny Marine denies any leak from its vessels."}
    assert flag_articles(ARTICLES, CLIENTS, WORDS, WV, top_n=10, threshold=0.999) == [out[0]]
    assert flag_articles(ARTICLES, CLIENTS, ["unknownword"], WV, 10, 0.0) == []
