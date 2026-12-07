import re
from datetime import datetime
from pathlib import Path
from typing import List
from urllib.parse import quote_plus

import fitz
from docx import Document as DocxDocument

try:
    from PIL import Image
except ImportError:  # pragma: no cover - optional OCR dependency
    Image = None

try:
    import pytesseract
except ImportError:  # pragma: no cover - optional OCR dependency
    pytesseract = None


class DocumentProcessingError(Exception):
    pass


def clean_legal_text(text: str) -> str:
    if not text:
        return ""

    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = re.sub(r"(?im)^\s*page\s*\d+\s*$", "", cleaned)
    cleaned = re.sub(r"(?im)^\s*\d+\s*$", "", cleaned)
    cleaned = cleaned.replace("\t", " ")
    cleaned = re.sub(r"[ \f\v]+", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    cleaned = re.sub(r" *\n *", "\n", cleaned)
    cleaned = re.sub(r"\n{2,}", "\n\n", cleaned)
    return cleaned.strip()


def extract_legal_metadata(text: str) -> dict:
    cleaned = clean_legal_text(text)
    if not cleaned:
        return {"case_name": "Untitled Legal Document", "court": "Unknown Court", "year": None}

    lines = [line.strip() for line in cleaned.splitlines() if line.strip()]
    if not lines:
        return {"case_name": "Untitled Legal Document", "court": "Unknown Court", "year": None}

    case_name = next((line for line in lines if " v. " in line), lines[0])
    case_name = re.sub(r"\s+(?=[,.;])", "", case_name).strip(" .;")

    court = "Unknown Court"
    for line in lines:
        if "court" in line.lower():
            court = line
            break

    court = re.sub(r",\s*(19|20)\d{2}\s*$", "", court, flags=re.IGNORECASE)
    court = re.sub(r"\s{2,}", " ", court).strip(" .;")

    year_match = re.search(r"\b(19\d{2}|20\d{2})\b", cleaned)
    year = int(year_match.group(0)) if year_match else None

    return {"case_name": case_name or "Untitled Legal Document", "court": court or "Unknown Court", "year": year}


def generate_legal_summary(text: str) -> str:
    cleaned = clean_legal_text(text)
    if not cleaned:
        return "No legal document text was available for summary generation."

    metadata = extract_legal_metadata(cleaned)
    sentences = _split_legal_sentences(cleaned)

    if not sentences:
        return f"{metadata['case_name']} concerns a legal dispute and requires document review."

    outcome_pattern = re.compile(r"\b(held|ordered|allowed|dismissed|quashed|remanded|affirmed|reversed|convicted|acquitted)\b", re.I)
    issue_pattern = re.compile(r"\b(issue|whether|question|challenge|dispute|argued|contended|claimed)\b", re.I)
    scored = []
    for index, sentence in enumerate(sentences):
        score = 0
        score += 4 if outcome_pattern.search(sentence) else 0
        score += 2 if issue_pattern.search(sentence) else 0
        score += 1 if re.search(r"\b(article\s+\d+|section\s+\d+|act|statute|provision|court|tribunal)\b", sentence, re.I) else 0
        if score:
            scored.append((score, index, sentence))
    selected = [sentence for _, _, sentence in sorted(scored, key=lambda row: (-row[0], row[1]))[:3]]
    if not selected:
        # An evidence-only fallback is safer than asserting what the court decided.
        selected = sentences[:2]
    summary = " ".join(selected)
    summary = re.sub(r"\s+", " ", summary).strip()

    if not summary:
        return f"{metadata['case_name']}: no reliable summary passage could be extracted. Review the original document."
    return f"{metadata['case_name']}: {summary}"


def _split_legal_sentences(text: str) -> list[str]:
    """Split legal prose without treating common citation abbreviations as sentence ends."""
    protected = re.sub(r"\b(v|vs|no|mr|mrs|dr|u\.s|e\.g|i\.e)\.", lambda match: match.group(0).replace(".", "<DOT>"), text, flags=re.I)
    parts = re.split(r"(?<=[.!?])\s+|\n+", protected)
    return [re.sub(r"<DOT>", ".", part).strip() for part in parts if part.strip()]


def extract_reasoning_steps(text: str) -> dict[str, list[str]]:
    cleaned = clean_legal_text(text)
    sentences = [re.sub(r"\s+", " ", sentence).strip() for sentence in _split_legal_sentences(cleaned)]

    step_patterns = {
        "facts": r"\b(alleged|applicant|appellant|arrest(?:ed)?|detain(?:ed|tion)?|occurred|petitioner|respondent|incident|on\s+\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|dated\s+\d{1,2})\b",
        "issues": r"\b(issue|question|whether|challenge|dispute|contend(?:ed)?|allege(?:d)?|claim(?:ed)?)\b",
        "laws": r"\b(article\s+\d+|section\s+\d+[a-z]?(?:\([\w]+\))?|[\w ]+\bact\s*,?\s*(?:\d{4})?|constitution|statute|provision|rule\s+\d+|regulation)\b",
        "precedents": r"\b(?:[A-Z][\w.&'-]*(?:\s+[A-Z][\w.&'-]*){0,5}\s+v\.?\s+[A-Z][\w.&'-]*(?:\s+[A-Z][\w.&'-]*){0,5})\b",
        "reasoning": r"\b(reason|because|therefore|observed|considered|found|reasoning|court held|court noted)\b",
        "conclusion": r"\b(held|ordered|dismissed|allowed|quashed|remanded|acquitted|convicted|concluded|accordingly|decree(?:d)?)\b",
    }

    results = {}
    for step, pattern in step_patterns.items():
        matches = [sentence for sentence in sentences if re.search(pattern, sentence, flags=re.IGNORECASE)]
        if step == "facts":
            matches = [sentence for sentence in matches if not re.search(r"\b(whether|question|issue|argued|contended|cited|article\s+\d+|section\s+\d+)\b", sentence, re.I)]
        # Put more informative, specific passages first while retaining source order for ties.
        matches = sorted(
            enumerate(dict.fromkeys(matches)),
            key=lambda row: (-min(len(row[1]), 350), row[0]),
        )
        results[step] = [sentence[:500] for _, sentence in matches[:3]]

    return results


def extract_citations(text: str) -> list[dict]:
    """Find likely case and provision references for a human to verify."""
    cleaned = clean_legal_text(text)
    candidates: list[dict] = []
    patterns = (
        ("Reported case citation", re.compile(r"\b(?:AIR\s+\d{4}\s+[A-Z][A-Za-z. ]{0,18}\s+\d+|\d{4}\s+\d+\s+SCC\s+\d+|\d{4}\s+INSC\s+\d+)\b", re.I)),
        ("Provision reference", re.compile(r"\b(?:Article|Section|Rule)\s+\d+[A-Za-z]?(?:\s*\([^)]+\))?(?:\s+of\s+(?:the\s+)?[A-Z][A-Za-z0-9().,'& -]{1,70})?", re.I)),
        ("Case name", re.compile(r"\b[A-Z][\w.&'-]*(?:\s+[A-Z][\w.&'-]*){0,5}\s+v\.?\s+[A-Z][\w.&'-]*(?:\s+[A-Z][\w.&'-]*){0,5}", re.I)),
    )
    seen: set[tuple[str, str]] = set()
    for citation_type, pattern in patterns:
        for match in pattern.finditer(cleaned):
            value = re.sub(r"\s+", " ", match.group(0)).strip(" ,.;:")
            key = (citation_type, value.casefold())
            if key in seen:
                continue
            seen.add(key)
            start, end = match.span()
            excerpt_start = max(0, cleaned.rfind("\n", 0, start) + 1, start - 110)
            excerpt_end = min(len(cleaned), end + 150)
            excerpt = re.sub(r"\s+", " ", cleaned[excerpt_start:excerpt_end]).strip()
            nearby = cleaned[max(0, start - 100):min(len(cleaned), end + 150)]
            has_reporter = citation_type == "Reported case citation" or bool(re.search(
                r"\b(?:AIR\s+\d{4}|\d{4}\s+\d+\s+SCC\s+\d+|\d{4}\s+INSC\s+\d+)\b",
                nearby,
                re.I,
            ))
            candidates.append({
                "citation": value,
                "type": citation_type,
                "status": "Reference found" if has_reporter or citation_type == "Provision reference" else "Check citation details",
                "note": "A reporter citation pattern was found; verify the citation and judgment." if has_reporter and citation_type != "Provision reference" else (
                    "Case name found without a nearby reporter citation. Add or verify the full citation if required." if citation_type == "Case name" else "Verify the provision and applicable Act in the source document."
                ),
                "excerpt": excerpt,
                "lookup_url": "https://indiankanoon.org/search/?formInput=" + quote_plus(value),
                "position": start,
            })

    candidates.sort(key=lambda item: item["position"])
    for item in candidates:
        item.pop("position")
    return candidates[:100]


_LEGAL_GLOSSARY = {
    "affidavit": "A written statement of facts that a person formally swears or affirms is true.",
    "appellant": "The party asking a higher court to review a lower court’s decision.",
    "applicant": "The person or organization asking a court or authority for an order.",
    "appeal": "A request for a higher court to review a decision.",
    "bail": "Conditional release from custody while a case continues, subject to legal requirements.",
    "burden of proof": "The obligation to establish the facts or legal standard required in a case.",
    "decree": "A formal court order that determines rights in a civil matter.",
    "detention": "Holding a person in custody or restricting their freedom under legal authority.",
    "due process": "Fair legal procedures that must be followed before certain rights can be taken away.",
    "injunction": "A court order requiring someone to do something or stop doing something.",
    "jurisdiction": "The legal authority of a court to hear a case or make a decision.",
    "natural justice": "Basic procedural fairness, including a fair hearing and an unbiased decision-maker.",
    "petition": "A formal written request asking a court to grant relief.",
    "precedent": "An earlier court decision that may guide how a later similar case is decided.",
    "respondent": "The party responding to a petition, appeal, or application.",
    "stay": "A court order temporarily pausing a proceeding or the effect of another order.",
}


def extract_glossary(text: str) -> list[dict]:
    cleaned = clean_legal_text(text)
    found = []
    for term, definition in _LEGAL_GLOSSARY.items():
        if re.search(rf"\b{re.escape(term)}\b", cleaned, re.I):
            found.append({"term": term.title(), "definition": definition})
    return found


def extract_timeline(text: str) -> list[dict]:
    cleaned = clean_legal_text(text)
    date_pattern = re.compile(
        r"\b(?:\d{1,2}[/-]\d{1,2}[/-](?:19|20)?\d{2}|"
        r"\d{1,2}(?:st|nd|rd|th)?\s+(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s*,?\s+(?:19|20)\d{2}|"
        r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+\d{1,2}(?:st|nd|rd|th)?\s*,?\s+(?:19|20)\d{2})\b",
        re.I,
    )
    entries = []
    seen = set()
    for sentence in _split_legal_sentences(cleaned):
        normalized_sentence = re.sub(r"\s+", " ", sentence).strip()
        for match in date_pattern.finditer(normalized_sentence):
            date_text = match.group(0)
            key = (date_text.casefold(), normalized_sentence.casefold())
            if key in seen:
                continue
            seen.add(key)
            clean_date = re.sub(r"(?<=\d)(?:st|nd|rd|th)\b", "", date_text, flags=re.I)
            parsed = None
            for date_format in ("%d/%m/%Y", "%d-%m-%Y", "%d/%m/%y", "%d-%m-%y", "%d %B %Y", "%d %b %Y", "%B %d %Y", "%b %d %Y"):
                try:
                    parsed = datetime.strptime(clean_date.replace(",", ""), date_format)
                    break
                except ValueError:
                    continue
            entries.append({"date": date_text, "event": normalized_sentence[:500], "sort_date": parsed, "position": len(entries)})
    entries.sort(key=lambda item: (item["sort_date"] is None, item["sort_date"] or datetime.max, item["position"]))
    return [{"date": item["date"], "event": item["event"]} for item in entries[:100]]


def build_review_checklist(text: str, analysis: dict, citations: list[dict], timeline: list[dict]) -> list[dict]:
    checks = []
    for label, key in (("Facts", "facts"), ("Issues", "issues"), ("Laws and provisions", "laws"), ("Precedents", "precedents"), ("Reasoning", "reasoning"), ("Conclusion", "conclusion")):
        if not analysis.get(key):
            checks.append({"item": f"Check whether the document contains identifiable {label.lower()} passages.", "status": "Review"})
    if not citations:
        checks.append({"item": "Check citations and legal references against the original document.", "status": "Review"})
    for citation in citations:
        if citation["status"] == "Check citation details":
            checks.append({"item": f"Verify the full reporter details for {citation['citation']}.", "status": "Review"})
    if not timeline:
        checks.append({"item": "Check dates and procedural events manually; no full dates were detected.", "status": "Review"})
    if not text.strip():
        checks.append({"item": "Confirm the document text was extracted correctly.", "status": "Review"})
    if not checks:
        checks.append({"item": "Review extracted passages and confirm each against the original document.", "status": "Review"})
    return checks[:30]


def extract_text_from_file(file_path: str) -> str:
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        return extract_pdf_text(file_path)
    if suffix == ".docx":
        return extract_docx_text(file_path)
    if suffix in {".txt"}:
        return path.read_text(encoding="utf-8", errors="ignore")
    if suffix in {".png", ".jpg", ".jpeg"}:
        return extract_image_text(file_path)
    raise DocumentProcessingError(f"Unsupported file type: {suffix}")


def extract_pdf_text(file_path: str) -> str:
    text_chunks: List[str] = []
    doc = fitz.open(file_path)
    for page in doc:
        text = page.get_text("text")
        if text.strip():
            text_chunks.append(text)
            continue

        # Scanned PDFs have no text layer. Use OCR as a fallback when configured.
        if Image is not None and pytesseract is not None:
            pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
            image = Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)
            recognized = _run_ocr(image)
            if recognized.strip():
                text_chunks.append(recognized)
        elif page.get_images(full=True):
            doc.close()
            raise DocumentProcessingError(
                "This PDF contains scanned pages without selectable text. Install Pillow and pytesseract and configure Tesseract OCR to analyze it."
            )
    doc.close()
    return "\n\n".join(text_chunks)


def extract_docx_text(file_path: str) -> str:
    document = DocxDocument(file_path)
    parts = [p.text.strip() for p in document.paragraphs if p.text.strip()]
    for table in document.tables:
        for row in table.rows:
            cells = [re.sub(r"\s+", " ", cell.text).strip() for cell in row.cells]
            nonempty_cells = [cell for cell in cells if cell]
            if nonempty_cells:
                parts.append(" | ".join(nonempty_cells))
    for section in document.sections:
        for region in (section.header, section.footer):
            region_text = " ".join(p.text.strip() for p in region.paragraphs if p.text.strip())
            if region_text and region_text not in parts:
                parts.append(region_text)
    return "\n".join(parts)


def extract_image_text(file_path: str) -> str:
    if Image is None or pytesseract is None:
        raise DocumentProcessingError("OCR is not configured for image documents.")

    image = Image.open(file_path)
    return _run_ocr(image)


def _run_ocr(image) -> str:
    try:
        return pytesseract.image_to_string(image)
    except Exception as exc:
        # OCR is an optional system dependency and can fail even when the Python
        # wrapper is installed (for example, if the Tesseract binary is missing).
        raise DocumentProcessingError(
            "OCR could not read this scanned document. Confirm Tesseract OCR is installed and available to the application."
        ) from exc


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 120) -> List[str]:
    if not text:
        return []

    cleaned = clean_legal_text(text)
    chunks: List[str] = []
    start = 0
    while start < len(cleaned):
        end = min(start + chunk_size, len(cleaned))
        chunk = cleaned[start:end]
        chunks.append(chunk)
        if end == len(cleaned):
            break
        start += chunk_size - overlap
    return chunks
