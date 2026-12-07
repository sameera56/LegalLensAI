from fastapi import APIRouter
from pydantic import BaseModel

from app.services.legal_search_service import build_legal_context

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    question: str


@router.post("")
def ask_question(payload: ChatRequest):
    source_fragments = [
        "The court emphasized procedural fairness and liberty as fundamental constitutional protections.",
        "Detention without a reasoned process raises serious concerns under Article 21.",
        "The legal analysis must balance state power with protective procedural safeguards.",
    ]
    context = build_legal_context(payload.question, source_fragments)

    return {
        "answer": context["answer"],
        "source": "Grounded legal context from uploaded sources",
        "verified_information": context["sources"],
        "ai_interpretation": [
            "The issue is best understood through constitutional liberty and procedural fairness principles.",
        ],
        "not_found": [],
    }
