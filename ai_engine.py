"""TF-IDF және Cosine Similarity арқылы тақырыпқа сәйкес сұрақтарды іріктеу."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def select_questions(question_bank, topic, count=5, difficulty=None):
    if not topic or not topic.strip():
        return []

    candidates = [
        q for q in question_bank
        if difficulty is None or q.get("difficulty") == difficulty
    ]
    if not candidates:
        return []

    documents = [
        topic + " " + q["topic"] + " " + q["question"] + " " + " ".join(q.get("keywords", []))
        for q in candidates
    ]

    # TF-IDF мәтіндегі маңызды сөздерді сандық векторға айналдырады.
    vectorizer = TfidfVectorizer(analyzer="char", ngram_range=(2, 4))
    matrix = vectorizer.fit_transform(documents)

    # Пайдаланушы енгізген тақырып пен сұрақ сипаттамасының ұқсастығы.
    topic_vector = vectorizer.transform([topic])
    similarities = cosine_similarity(topic_vector, matrix).flatten()

    ranked = sorted(
        zip(candidates, similarities),
        key=lambda item: item[1],
        reverse=True
    )

    # Егер ұқсастық төмен болса да, сұрақтарды көрсетуге болады:
    # бұл шағын оқу деректер жиынтығының шектеуі ретінде құжатталады.
    return [item[0] for item in ranked[:min(count, len(ranked))]]
