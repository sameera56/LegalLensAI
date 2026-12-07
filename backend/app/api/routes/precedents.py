from fastapi import APIRouter
from pydantic import BaseModel
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
import re

from app.database.database import get_db
from app.models.document import Document
from app.models.user import User
from app.services.auth_service import get_current_user
from app.services.document_service import extract_text_from_file
from app.services.legal_search_service import rank_legal_matches

router = APIRouter(prefix="/precedents", tags=["precedents"])


class PrecedentRequest(BaseModel):
    document_id: str
    top_k: int = 5


@router.post("")
def find_similar_cases(
    payload: PrecedentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    document = db.query(Document).filter(
        Document.id == payload.document_id,
        Document.user_id == current_user.id,
    ).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    text = extract_text_from_file(document.storage_path)
    results = rank_legal_matches(text, top_k=max(1, min(payload.top_k, 20)))
    return {
        "document_id": payload.document_id,
        "top_k": max(1, min(payload.top_k, 20)),
        "match_method": "Topic phrase overlap against the bundled case library; results are candidates for review, not validated precedent advice.",
        "results": [
            {
                **item,
                "similarity_score": item["relevance"],
                "classification": "Candidate match",
                "why_relevant": item["why"],
                "related_provisions": [topic for topic in item["matched_topics"] if re.match(r"article|section", topic, re.I)],
            }
            for item in results
        ],
    }
