from typing import Any, Dict, List

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.config import settings


def find_similar_complaints(
    title: str,
    description: str,
    existing_complaints: List[Dict[str, Any]],
    threshold: float | None = None,
    top_k: int = 3,
) -> List[Dict[str, Any]]:
    """
    Compute TF-IDF vectors and cosine similarity between an incoming complaint
    and existing records to surface duplicates and related issues.
    """
    if not existing_complaints:
        return []

    min_score = threshold if threshold is not None else settings.DUPLICATE_THRESHOLD
    query_doc = f"{title} {description}".strip()
    corpus = [f"{item['title']} {item['description']}".strip() for item in existing_complaints]

    try:
        vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
        )
        tfidf_matrix = vectorizer.fit_transform([query_doc] + corpus)
    except ValueError:
        return []

    similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()

    matches: List[Dict[str, Any]] = []
    for idx, score in enumerate(similarities):
        score_val = float(score)
        if score_val >= min_score:
            record = existing_complaints[idx]
            match_label = "Likely Duplicate" if score_val >= 0.70 else "Related Issue"
            matches.append(
                {
                    "id": record["id"],
                    "title": record["title"],
                    "status": record["status"],
                    "department": record["department"],
                    "similarity_score": round(score_val, 3),
                    "similarity_percent": round(score_val * 100, 1),
                    "match_type": match_label,
                }
            )

    matches.sort(key=lambda x: x["similarity_score"], reverse=True)
    return matches[:top_k]
