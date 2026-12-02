import json
import re

from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


ROOT = Path(__file__).resolve().parent.parent
DOCUMENTS_FILE = ROOT / "data" / "documents.json"


def load_documents():
    with open(DOCUMENTS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def create_chunks(documents, chunk_size, chunk_overlap):
    chunks = []

    for document in documents:
        source = document.get("source", document.get("filename", "unknown"))
        content = document.get("text", "")

        words = content.split()
        start = 0

        while start < len(words):
            end = start + chunk_size
            chunk_text = " ".join(words[start:end])

            if chunk_text.strip():
                chunks.append({
                    "source": source,
                    "text": chunk_text
                })

            if end >= len(words):
                break

            start = end - chunk_overlap

    return chunks


def keyword_score(query, text):
    query_words = set(re.findall(r"\b[a-zA-Z0-9]+\b", query.lower()))
    text_words = set(re.findall(r"\b[a-zA-Z0-9]+\b", text.lower()))

    if not query_words:
        return 0.0

    return len(query_words.intersection(text_words)) / len(query_words)


def retrieve(question, variant):
    documents = load_documents()

    chunks = create_chunks(
        documents,
        variant["chunk_size"],
        variant["chunk_overlap"]
    )

    if not chunks:
        return []

    texts = [chunk["text"] for chunk in chunks]

    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english"
    )

    matrix = vectorizer.fit_transform(texts + [question])
    document_vectors = matrix[:-1]
    question_vector = matrix[-1]

    vector_scores = cosine_similarity(
        question_vector,
        document_vectors
    ).flatten()

    results = []

    for index, chunk in enumerate(chunks):
        vector_score = float(vector_scores[index])
        keyword = keyword_score(question, chunk["text"])

        if variant["retrieval_type"] == "vector":
            final_score = vector_score
        else:
            final_score = (0.6 * vector_score) + (0.4 * keyword)

        if variant.get("reranker", False):
            final_score = (0.7 * final_score) + (0.3 * keyword)

        results.append({
            "source": chunk["source"],
            "text": chunk["text"],
            "score": round(final_score, 6),
            "vector_score": round(vector_score, 6),
            "keyword_score": round(keyword, 6)
        })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:variant["top_k"]]

