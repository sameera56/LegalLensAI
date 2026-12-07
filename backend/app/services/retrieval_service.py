import re
from typing import List


class LegalRetrievalService:
    def __init__(self):
        self.documents = []

    def index_documents(self, documents: List[dict]):
        self.documents = []
        for document in documents:
            text = document.get("text", "")
            if not text:
                continue
            chunks = self._chunk_text(text)
            for index, chunk in enumerate(chunks):
                self.documents.append(
                    {
                        "document_id": document.get("id", f"doc-{len(self.documents)}"),
                        "title": document.get("title", "Untitled document"),
                        "chunk_index": index,
                        "content": chunk,
                    }
                )

    def _chunk_text(self, text: str, chunk_size: int = 180, overlap: int = 40) -> List[str]:
        text = re.sub(r"\s+", " ", text).strip()
        if not text:
            return []

        chunks = []
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunk = text[start:end]
            chunks.append(chunk)
            if end == len(text):
                break
            start += max(1, chunk_size - overlap)
        return chunks

    def _vector_score(self, query: str, chunk: str) -> float:
        query_terms = re.findall(r"[a-zA-Z]+", query.lower())
        chunk_terms = re.findall(r"[a-zA-Z]+", chunk.lower())
        qset = set(query_terms)
        cset = set(chunk_terms)

        if not qset:
            return 0.0

        overlap = qset & cset
        if not overlap:
            return 0.0

        lexical_overlap = len(overlap) / max(1, len(qset))
        semantic_boost = 0.0

        concept_map = {
            "liberty": ["liberty", "freedom", "rights"],
            "fairness": ["fairness", "fair", "procedure", "procedural"],
            "judicial": ["judicial", "court", "review", "decision"],
            "article21": ["article", "21"],
        }

        for concept, synonyms in concept_map.items():
            if any(term in query.lower() for term in [concept] + synonyms) and any(term in chunk.lower() for term in synonyms):
                semantic_boost += 0.2

        phrase_boost = 0.2 if any(term in chunk.lower() for term in ["article 21", "procedural fairness", "fair procedure", "reasoned review", "liberty"]) else 0.0
        return round(min(1.0, lexical_overlap + semantic_boost + phrase_boost), 4)

    def _score_chunk(self, query: str, chunk: str) -> float:
        return self._vector_score(query, chunk)

    def search(self, query: str, top_k: int = 3):
        results = []
        for item in self.documents:
            score = self._score_chunk(query, item["content"])
            if score <= 0:
                continue
            results.append(
                {
                    "document_id": item["document_id"],
                    "title": item["title"],
                    "chunk_index": item["chunk_index"],
                    "content": item["content"],
                    "score": score,
                }
            )

        results.sort(key=lambda item: item["score"], reverse=True)
        return results[:top_k]

    def semantic_search(self, query: str, top_k: int = 3):
        return self.search(query, top_k=top_k)
