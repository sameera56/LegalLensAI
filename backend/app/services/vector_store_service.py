import math
import re
from typing import List


class LegalVectorStore:
    def __init__(self):
        self.documents = []
        self.embedding_cache = {}

    def _tokenize(self, text: str):
        return re.findall(r"[a-zA-Z]+", text.lower())

    def _embedding(self, text: str):
        tokens = self._tokenize(text)
        if not tokens:
            return {}

        vector = {}
        for token in tokens:
            vector[token] = vector.get(token, 0) + 1
        return vector

    def _l2_norm(self, vector):
        return math.sqrt(sum(value * value for value in vector.values()))

    def _cosine_similarity(self, left, right):
        if not left or not right:
            return 0.0

        shared_terms = set(left) & set(right)
        if not shared_terms:
            return 0.0

        numerator = sum(left[token] * right[token] for token in shared_terms)
        denominator = self._l2_norm(left) * self._l2_norm(right)
        if denominator == 0:
            return 0.0
        return numerator / denominator

    def index_documents(self, documents: List[dict]):
        self.documents = []
        self.embedding_cache = {}
        for document in documents:
            text = document.get("text", "")
            if not text:
                continue
            embedding = self._embedding(text)
            self.embedding_cache[document.get("id", f"doc-{len(self.documents)}")] = embedding
            self.documents.append(
                {
                    "document_id": document.get("id", f"doc-{len(self.documents)}"),
                    "title": document.get("title", "Untitled document"),
                    "text": text,
                    "embedding": embedding,
                }
            )

    def search(self, query: str, top_k: int = 3):
        query_embedding = self._embedding(query)
        if not query_embedding:
            return []

        scored = []
        for document in self.documents:
            similarity = self._cosine_similarity(query_embedding, document["embedding"])
            if similarity <= 0:
                continue
            scored.append(
                {
                    "document_id": document["document_id"],
                    "title": document["title"],
                    "text": document["text"],
                    "score": round(similarity, 4),
                }
            )

        scored.sort(key=lambda item: item["score"], reverse=True)
        return scored[:top_k]
