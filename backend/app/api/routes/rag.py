from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from pathlib import Path
import re
from uuid import UUID
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.document import Document
from app.models.user import User
from app.services.auth_service import get_optional_current_user
from app.services.document_service import DocumentProcessingError, extract_text_from_file
from app.services.rag_service import LegalRAGService

router = APIRouter(prefix="/rag", tags=["rag"])

_sample_dir = Path(__file__).resolve().parents[4] / "data" / "sample_documents"
_documents = []
for _path in sorted(_sample_dir.glob("*.txt")):
    if _path.stem == "demo_case":
        continue
    _text = _path.read_text(encoding="utf-8", errors="replace")
    _source = re.search(r"(?im)^Source URL:\s*(https?://\S+)", _text) or re.search(r"(?im)^Source:\s*(https?://\S+)", _text)
    _documents.append({
        "id": _path.stem,
        "title": _path.stem.replace("_", " ").title(),
        "text": _text,
        "source_url": _source.group(1).rstrip(".)") if _source else None,
        "source_type": "Bundled public judgment text; verify with the official court record",
    })
class RAGRequest(BaseModel):
    question: str
    top_k: int = 3
    document_id: str | None = None


@router.post("")
def ask_rag(
    payload: RAGRequest,
    current_user: User | None = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    if not payload.question.strip():
        return {"answer": "Enter a legal question to search the indexed sources.", "citations": []}
    service = LegalRAGService()
    indexed = list(_documents)
    if payload.document_id and not current_user:
        raise HTTPException(status_code=401, detail="Sign in to ask questions about your uploaded document.")
    document_uuid = None
    if payload.document_id:
        try:
            document_uuid = UUID(payload.document_id)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail="The uploaded document ID is invalid. Re-upload the document and try again.") from exc
    if current_user:
        query = db.query(Document).filter(Document.user_id == current_user.id)
        if document_uuid:
            query = query.filter(Document.id == document_uuid)
            if not query.first():
                raise HTTPException(status_code=404, detail="Uploaded document not found.")
        for document in query.all():
            try:
                text = extract_text_from_file(document.storage_path)
            except (OSError, DocumentProcessingError):
                continue
            indexed.append({"id": str(document.id), "title": document.file_name, "text": text, "source_type": "User-uploaded document"})
    if payload.document_id:
        indexed = [item for item in indexed if item.get("id") == payload.document_id]
    service.index_documents(indexed)
    return service.answer_question(payload.question, top_k=max(1, min(payload.top_k, 8)))
