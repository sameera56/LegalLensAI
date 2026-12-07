from app.services.document_service import (
    chunk_text,
    clean_legal_text,
    extract_legal_metadata,
    extract_text_from_file,
    generate_legal_summary,
)


def test_chunk_text_basic():
    text = "legal text " * 100
    chunks = chunk_text(text, chunk_size=200, overlap=50)
    assert len(chunks) > 0
    assert all(isinstance(chunk, str) for chunk in chunks)


def test_extract_text_from_file_txt(tmp_path):
    file = tmp_path / "sample.txt"
    file.write_text("This is a legal judgment summary.", encoding="utf-8")

    result = extract_text_from_file(str(file))
    assert "legal judgment summary" in result.lower()


def test_extract_legal_metadata_and_summary():
    text = """
    State of New York v. Thompson
    Court of Appeals of New York, 2024.

    The court examined whether the statute was applied consistently.
    The respondent argued that procedural safeguards were insufficient.
    The court held that the statute was valid and remanded for reconsideration.
    """

    metadata = extract_legal_metadata(text)
    summary = generate_legal_summary(text)

    assert metadata["case_name"] == "State of New York v. Thompson"
    assert metadata["year"] == 2024
    assert "Court of Appeals" in metadata["court"]
    assert len(summary) > 80
    assert summary.startswith("State of New York v. Thompson")
    assert "statute" in summary.lower()


def test_clean_legal_text_removes_noise():
    text = "\n\nPAGE 1\nThis is a   legal judgment.\n\n\tThis sentence has extra spaces.\n"

    cleaned = clean_legal_text(text)
    assert "PAGE 1" not in cleaned
    assert "  " not in cleaned
    assert "legal judgment" in cleaned.lower()
