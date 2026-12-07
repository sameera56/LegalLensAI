import re
import math
from collections import Counter
from typing import List


class LegalRAGService:
    def __init__(self):
        self.documents = []

    def index_documents(self, documents: List[dict]):
        self.documents = []
        for document in documents:
            text = (document.get("text") or "").strip()
            if not text:
                continue
            chunks = self._chunk_text(text)
            for index, chunk in enumerate(chunks):
                self.documents.append(
                    {
                        "document_id": document.get("id", f"doc-{len(self.documents)}"),
                        "document_title": document.get("title", "Untitled document"),
                        "chunk_index": index,
                        "content": chunk,
                        "source_url": document.get("source_url"),
                        "source_type": document.get("source_type", "Indexed document passage"),
                    }
                )

    def _chunk_text(self, text: str, chunk_size: int = 700, overlap: int = 100) -> List[str]:
        text = re.sub(r"\s+", " ", text).strip()
        if not text:
            return []
        sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", text) if part.strip()]
        chunks, current = [], ""
        for sentence in sentences:
            if current and len(current) + len(sentence) + 1 > chunk_size:
                chunks.append(current)
                tail = current[-overlap:] if overlap else ""
                current = f"{tail} {sentence}".strip()
            else:
                current = f"{current} {sentence}".strip()
        if current:
            chunks.append(current)
        return chunks

    def _score_chunk(self, question: str, chunk: str) -> float:
        stop_words = {"the", "and", "for", "with", "from", "that", "this", "what", "when", "where", "which", "does", "did", "was", "are", "can", "how", "under", "about", "into", "have", "has"}
        query_terms = [term for term in re.findall(r"[a-z0-9]+", question.lower()) if len(term) > 2 and term not in stop_words]
        chunk_terms = re.findall(r"[a-z0-9]+", chunk.lower())
        if not query_terms or not chunk_terms:
            return 0.0
        frequencies = Counter(chunk_terms)
        length_norm = 0.5 + 0.5 * len(chunk_terms) / 120
        score = sum((1 + math.log(frequencies[term])) / length_norm for term in set(query_terms) if frequencies[term])
        return round(score / max(1, len(set(query_terms))), 4)

    def answer_question(self, question: str, top_k: int = 2):
        ranked = []
        for item in self.documents:
            score = self._score_chunk(question, item["content"])
            if score <= 0:
                continue
            ranked.append(
                {
                    "document_id": item["document_id"],
                    "document_title": item["document_title"],
                    "chunk_index": item["chunk_index"],
                    "content": item["content"],
                    "score": score,
                }
            )

        ranked.sort(key=lambda item: item["score"], reverse=True)
        selected = ranked[:top_k]

        if not selected:
            return {
                "answer": "No relevant legal passages were found in the indexed sources for this question.",
                "citations": [],
            }

        evidence = " ".join(item["content"] for item in selected)
        answer = "Relevant indexed passages: " + " ".join(
            f'“{item["content"][:420]}”' for item in selected
        ) + " Review the cited source text before relying on these excerpts."

        citations = [
            {
                "document_id": item["document_id"],
                "document_title": item["document_title"],
                "chunk_index": item["chunk_index"],
                "source_url": item.get("source_url"),
                "source_type": item.get("source_type"),
                "relevance": item["score"],
                "excerpt": item["content"],
            }
            for item in selected
        ]

        return {
            "answer": answer,
            "citations": citations,
        }
