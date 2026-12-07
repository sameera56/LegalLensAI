from pathlib import Path
import uuid
from io import BytesIO
import re
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.database import get_db
from app.models.document import Document
from app.models.user import User
from app.services.auth_service import get_current_user
from app.services.legal_search_service import (
    LEGAL_CASES,
    count_party_cases,
    extract_case_parties,
    rank_legal_matches,
)
from app.services.document_service import (
    DocumentProcessingError,
    extract_legal_metadata,
    extract_citations,
    extract_glossary,
    extract_reasoning_steps,
    extract_timeline,
    build_review_checklist,
    extract_text_from_file,
    generate_legal_summary,
)
from app.services.brief_export_service import collect_brief_data, create_docx_brief, create_pdf_brief

router = APIRouter(prefix="/documents", tags=["documents"])


ALLOWED_TYPES = {".pdf", ".docx", ".txt", ".png", ".jpg", ".jpeg"}


@router.post("/upload")
def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file selected")

    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    original_name = Path(file.filename).name[:255]
    ext = Path(original_name).suffix.lower()
    content = file.file.read(settings.max_file_size_mb * 1024 * 1024 + 1)
    if len(content) > settings.max_file_size_mb * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File exceeds maximum allowed size")
    if not content:
        raise HTTPException(status_code=400, detail="The selected file is empty.")
    signatures = {
        ".pdf": content.startswith(b"%PDF-"),
        ".docx": content.startswith(b"PK\x03\x04"),
        ".png": content.startswith(b"\x89PNG\r\n\x1a\n"),
        ".jpg": content.startswith(b"\xff\xd8\xff"),
        ".jpeg": content.startswith(b"\xff\xd8\xff"),
        ".txt": True,
    }
    if not signatures.get(ext, False):
        raise HTTPException(status_code=400, detail="The file contents do not match the selected file type.")
    if ext == ".txt":
        try:
            content.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise HTTPException(status_code=400, detail="Text files must use UTF-8 encoding.") from exc

    upload_dir = Path(settings.file_upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    saved_path = upload_dir / f"{uuid.uuid4().hex}{ext}"
    saved_path.write_bytes(content)

    try:
        text = extract_text_from_file(str(saved_path))
        if not text.strip():
            saved_path.unlink(missing_ok=True)
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="No readable text was found in this document. Try a text-based PDF/DOCX/TXT file or enable OCR for scanned images.",
            )
        metadata = extract_legal_metadata(text)
        summary = generate_legal_summary(text)
        reasoning_steps = extract_reasoning_steps(text)
        citations = extract_citations(text)
        timeline = extract_timeline(text)
        glossary = extract_glossary(text)
        review_checklist = build_review_checklist(text, reasoning_steps, citations, timeline)
    except DocumentProcessingError as exc:
        saved_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        saved_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="The file could not be parsed. Confirm it is a valid, readable document of the selected type.",
        ) from exc

    document = Document(
        user_id=current_user.id,
        file_name=original_name,
        original_name=original_name,
        file_type=ext,
        file_size=len(content),
        storage_path=str(saved_path.resolve()),
        status="processed" if summary and any(reasoning_steps.values()) else "needs_review",
        case_name=metadata.get("case_name"),
        court=metadata.get("court"),
        year=metadata.get("year"),
        summary=summary,
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    parties = extract_case_parties(document.case_name)
    uploaded_case_names = [
        case_name
        for (case_name,) in db.query(Document.case_name)
        .filter(Document.user_id == current_user.id, Document.case_name.isnot(None))
        .all()
    ]
    case_library_names = [case["case_name"] for case in LEGAL_CASES] + uploaded_case_names

    return {
        "message": "Document uploaded successfully",
        "document_id": str(document.id),
        "status": document.status,
        "analysis_status": "ready" if any(reasoning_steps.values()) else "needs_review",
        "analysis_note": "Automated extraction found passages to review." if any(reasoning_steps.values()) else "Text was extracted, but no passages matched the analysis categories. Review the full document manually.",
        "case_name": document.case_name,
        "court": document.court,
        "year": document.year,
        "summary": document.summary,
        "analysis": reasoning_steps,
        "citations": citations,
        "citation_check_note": "Automated pattern checks are preliminary. Search links help you verify references; they do not confirm that a citation is valid or authoritative.",
        "timeline": timeline,
        "glossary": glossary,
        "review_checklist": review_checklist,
        "parties": [
            {
                "name": party,
                "case_count": count_party_cases(party, case_library_names),
            }
            for party in parties
        ],
        "case_count_scope": "Built-in demo precedents and your uploaded cases",
        "similar_cases": rank_legal_matches(text, top_k=len(LEGAL_CASES)),
    }


@router.get("")
def list_documents(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    documents = db.query(Document).filter(Document.user_id == current_user.id).all()
    return [{
        "id": str(doc.id),
        "file_name": doc.file_name,
        "status": doc.status,
        "file_type": doc.file_type,
        "created_at": doc.created_at,
    } for doc in documents]


@router.get("/{document_id}")
def get_document(document_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    document = db.query(Document).filter(Document.id == document_id, Document.user_id == current_user.id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return {
        "id": str(document.id),
        "file_name": document.file_name,
        "status": document.status,
        "file_type": document.file_type,
        "case_name": document.case_name,
        "court": document.court,
        "year": document.year,
    }


@router.get("/{document_id}/brief")
def download_case_brief(
    document_id: str,
    format: str = Query("pdf", pattern="^(pdf|docx)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        parsed_id = UUID(document_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Document not found.") from exc
    document = db.query(Document).filter(
        Document.id == parsed_id,
        Document.user_id == current_user.id,
    ).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")
    try:
        text = extract_text_from_file(document.storage_path)
    except (OSError, ValueError, DocumentProcessingError) as exc:
        raise HTTPException(status_code=422, detail="The source document could not be read to prepare the brief.") from exc

    data = collect_brief_data(document, text)
    if format == "docx":
        content = create_docx_brief(data)
        media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    else:
        content = create_pdf_brief(data)
        media_type = "application/pdf"
    safe_stem = re.sub(r"[^A-Za-z0-9_-]+", "-", Path(document.file_name).stem).strip("-") or "case"
    filename = f"{safe_stem}-case-review-brief.{format}"
    return StreamingResponse(
        BytesIO(content),
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    document = db.query(Document).filter(Document.id == document_id, Document.user_id == current_user.id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    stored_path = Path(document.storage_path).resolve()
    upload_root = Path(settings.file_upload_dir).resolve()
    if stored_path.parent == upload_root and stored_path.is_file():
        stored_path.unlink()
    db.delete(document)
    db.commit()
    return None
