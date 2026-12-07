from fastapi import APIRouter, Query

from app.services.retrieval_service import LegalRetrievalService

router = APIRouter(prefix="/retrieval", tags=["retrieval"])

_service = LegalRetrievalService()
_service.index_documents([
    {
        "id": "doc-1",
        "title": "Procedural fairness and liberty",
        "text": "The court emphasized procedural fairness and liberty as essential constitutional protections. Detention without a reasoned process raises serious concerns under Article 21.",
    },
    {
        "id": "doc-2",
        "title": "Due process principles",
        "text": "The legal framework requires a fair process before depriving an individual of liberty and ensures reasoned judicial review.",
    },
])


@router.get("")
def search_documents(
    q: str = Query(..., description="Search indexed legal text semantically and by keyword."),
    top_k: int = 3,
):
    return {
        "query": q,
        "results": _service.search(q, top_k=top_k),
    }
