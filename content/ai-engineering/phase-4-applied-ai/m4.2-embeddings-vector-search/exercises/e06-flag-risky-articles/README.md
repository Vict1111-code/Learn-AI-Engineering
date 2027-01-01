# E06. Flag the news that a risk team must read

**Scenario.** An insurance company in Port Harcourt insures factories and oil service firms. Its risk team cannot read 500 news articles a day, but it must not miss the one that says a client spilled oil into a river. You build a small screen: for every sentence that names one of the clients, compare its embedding with the embeddings of a few warning words ("spill", "pollution", "leak"), give each article one score, and put the highest-scoring articles on the team's desk. This is exact search (lesson 3) used for alerts instead of answers.

You need NumPy. The tests give you tiny made-up word vectors, a fake embedding model: a sentence's vector is the **average** of the vectors of its known words. Real systems embed the whole sentence with a model instead; the rest of the code stays the same.

**Task.**

- `sentence_vector(text, word_vectors)`: take the lower-case words (`re.findall(r"[a-z]+", text.lower())`), keep those in `word_vectors`, and return the mean of their vectors as a NumPy array. Return `None` if no word is known.
- `split_sentences(text)`: split after `.`, `!` or `?` followed by whitespace (`re.split(r"(?<=[.!?])\s+", text.strip())`) and drop empty pieces.
- `cosine(a, b)`: cosine similarity; `0.0` if either vector has length 0.
- `article_score(article, companies, keywords, word_vectors)`: `article` is `{"id", "headline", "body"}`. Look at the sentences of the headline and then of the body. A sentence *mentions a client* if it contains a company name, compared in lower case. For each such sentence with a vector, its score is its **highest** cosine with any keyword's vector (keywords without a vector are skipped). Return `(score, sentence)` for the best sentence (the first one wins a tie), or `(0.0, None)` when no sentence qualifies.
- `flag_articles(articles, companies, keywords, word_vectors, top_n, threshold)`: score every article and return at most `top_n` dicts `{"id", "score", "sentence"}` with a score of at least `threshold`, highest score first, ties by `id`. Round `score` to 4 decimals (after sorting).

**Why this is a piece of the project.** The project's search service is measured on a golden set. This exercise is the same machinery, vectors and a similarity, pointed the other way: instead of "find the article for this question", it is "find the articles that match this worry". In the project, add a test that a known alert article is flagged.

**What if** you chose "crude" or "discharge" as warning words? Both have other meanings ("crude jokes", "discharged from hospital"), and the team would be flooded with false alarms until they stop reading the list. Pick warning words that mean one thing, and check the flagged list by hand every week.

*Adapted from the 01 Edu subject [NLP Scraper, the scandal detection step](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/nlp-scraper), rewritten for this course.*
