import re
from pathlib import Path
from typing import List
from urllib.parse import quote_plus

from app.services.document_service import extract_legal_metadata, generate_legal_summary

LEGAL_CASES = [
    {
        "case_name": "Hussainara Khatoon v. State of Bihar",
        "court": "Supreme Court of India",
        "year": 1979,
        "keywords": [
            "prolonged incarceration",
            "due process",
            "liberty",
            "procedural fairness",
            "article 21",
            "detention",
        ],
        "summary": "The judgment addressed prolonged incarceration and emphasized the importance of fair procedure and liberty guarantees.",
        "source_type": "Demo metadata only; confirm the candidate and full text at the source record.",
    },
    {
        "case_name": "Maneka Gandhi v. Union of India",
        "court": "Supreme Court of India",
        "year": 1978,
        "keywords": [
            "fair procedure",
            "liberty",
            "due process",
            "article 21",
            "natural justice",
            "procedural safeguards",
        ],
        "summary": "The court broadened the meaning of personal liberty and explained that fairness and procedure are central to constitutional protection.",
        "source_type": "Demo metadata only; confirm the candidate and full text at the source record.",
    },
    {
        "case_name": "A.K. Gopalan v. State of Madras",
        "court": "Supreme Court of India",
        "year": 1950,
        "keywords": [
            "personal liberty",
            "procedure",
            "fundamental rights",
            "state power",
        ],
        "summary": "This precedent emphasizes the legal limits of state power in relation to liberty and due process.",
        "source_type": "Demo metadata only; confirm the candidate and full text at the source record.",
    },
    {
        "case_name": "K.S. Puttaswamy v. Union of India",
        "court": "Supreme Court of India",
        "year": 2017,
        "keywords": [
            "privacy",
            "liberty",
            "constitutional morality",
            "due process",
            "fundamental rights",
        ],
        "summary": "The decision reaffirmed the centrality of liberty, dignity, and constitutional protections in legal reasoning.",
        "source_type": "Demo metadata only; confirm the candidate and full text at the source record.",
    },
]

_TOPIC_TERMS = (
    "bail", "arrest", "criminal procedure", "privacy", "fundamental rights", "consumer protection",
    "medical negligence", "contract", "frustration of contract", "family law", "divorce",
    "environment", "pollution", "detention", "liberty", "due process", "article 21",
)


def _load_bundled_cases() -> list[dict]:
    sample_dir = Path(__file__).resolve().parents[3] / "data" / "sample_documents"
    cases = []
    for path in sorted(sample_dir.glob("*.txt")):
        text = path.read_text(encoding="utf-8", errors="replace")
        source_match = re.search(r"(?im)^Source URL:\s*(https?://\S+)", text)
        if not source_match or "fictional" in text[:800].lower():
            continue
        metadata = extract_legal_metadata(text)
        case_name_match = re.search(r"(?im)^Case:\s*(.+)$", text)
        title_match = re.search(r"(?im)^Page title:\s*(.+)$", text)
        case_name = (case_name_match.group(1).strip() if case_name_match else metadata["case_name"])
        if case_name == "Untitled Legal Document" and title_match:
            case_name = re.split(r"\s+on\s+\d", title_match.group(1), maxsplit=1, flags=re.I)[0]
        court_match = re.search(r"(?im)^\s*(Supreme Court of India|High Court of [^\n]+)", text)
        year_match = re.search(r"\b(19\d{2}|20\d{2})\b", title_match.group(1) if title_match else text[:1000])
        matched_topics = [topic for topic in _TOPIC_TERMS if topic in text.lower()]
        cases.append({
            "case_name": case_name,
            "court": court_match.group(1).strip() if court_match else metadata["court"],
            "year": int(year_match.group(1)) if year_match else metadata["year"],
            "keywords": matched_topics,
            "summary": generate_legal_summary(text),
            "source_record_url": source_match.group(1).rstrip(".)"),
            "source_type": "Bundled public judgment text; verify against official court record",
        })
    return cases


LEGAL_CASES.extend(_load_bundled_cases())

LEGAL_TOPIC_SYNONYMS = {
    "procedural fairness": ("fair procedure", "procedural safeguards", "due process"),
    "fair procedure": ("procedural fairness", "procedural safeguards", "due process"),
    "liberty": ("personal liberty",),
}


def _normalize_query(text: str) -> str:
    return re.sub(r"[^a-z0-9\s]", " ", text.lower())


def rank_legal_matches(query: str, top_k: int = 3):
    normalized_query = _normalize_query(query)
    expanded_query = normalized_query
    for topic, synonyms in LEGAL_TOPIC_SYNONYMS.items():
        if topic in normalized_query:
            expanded_query += " " + " ".join(synonyms)

    ranked = []
    for case in LEGAL_CASES:
        matched_terms = []
        for term in case["keywords"]:
            if term in expanded_query:
                matched_terms.append(term)

        if not matched_terms:
            continue

        ranked.append(
            {
                "case_name": case["case_name"],
                "court": case["court"],
                "year": case["year"],
                "relevance": min(98, 70 + 10 * len(matched_terms)),
                "why": "This judgment matches the uploaded document on " + ", ".join(matched_terms) + ".",
                "summary": case["summary"],
                "matched_topics": matched_terms,
                "source_url": (
                    "https://indiankanoon.org/search/?formInput="
                    + quote_plus(f"{case['case_name']} {case['year']}")
                ),
                "source_record_url": case.get("source_record_url"),
                "source_type": case.get("source_type", "Demo topic match; verify the full judgment"),
            }
        )

    ranked.sort(key=lambda item: item["relevance"], reverse=True)
    return ranked[:top_k]


def extract_case_parties(case_name: str | None) -> list[str]:
    if not case_name:
        return []
    parties = re.split(r"\s+v\.?\s+", case_name, maxsplit=1, flags=re.IGNORECASE)
    if len(parties) != 2:
        return []
    return [party.strip(" .,:;") for party in parties if party.strip(" .,:;")]


def count_party_cases(party: str, case_names: list[str]) -> int:
    normalized_party = _normalize_query(party).strip()
    if not normalized_party:
        return 0
    return sum(
        normalized_party in _normalize_query(case_name)
        for case_name in case_names
        if case_name
    )


def build_legal_context(question: str, source_fragments: List[str]):
    normalized_question = question.lower()
    answer_parts = []
    citations = []

    for fragment in source_fragments:
        if fragment:
            citations.append(fragment)

    if "liberty" in normalized_question or "fairness" in normalized_question or "procedure" in normalized_question:
        answer_parts.append(
            "The legal position emphasizes that liberty and procedural fairness are core constitutional protections. "
            "Courts generally require a reasoned process before depriving a person of liberty or imposing serious restrictions."
        )

    if any(keyword in normalized_question for keyword in ["article 21", "liberty", "fairness", "procedure", "detention"]) or any(
        "article 21" in fragment.lower() for fragment in source_fragments
    ):
        answer_parts.append(
            "Article 21 is commonly cited for protecting life, liberty, and due process. The jurisprudence stresses fair procedure and reasoned decision-making."
        )

    if not answer_parts:
        answer_parts.append("The source material highlights the importance of a principled legal analysis grounded in the facts, constitutional provisions, and procedural safeguards involved.")

    answer = " ".join(answer_parts)
    return {
        "question": question,
        "answer": answer,
        "sources": citations,
    }
