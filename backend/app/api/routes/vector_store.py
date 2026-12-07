from fastapi import APIRouter, Query

from app.services.vector_store_service import LegalVectorStore

router = APIRouter(prefix="/vector", tags=["vector"])

_store = LegalVectorStore()
_store.index_documents([
    {
        "id": "doc-1",
        "title": "Due process safeguards",
        "text": "The court held that fair procedure and reasoned review are essential before depriving a person of liberty.",
    },
    {
        "id": "doc-2",
        "title": "Contract compliance",
        "text": "The parties discussed written obligations and performance duties under the commercial agreement.",
    },
])


@router.get("")
def vector_search(
    q: str = Query(..., description="Search the vector store using semantic similarity."),
    top_k: int = 3,
):
    return {
        "query": q,
        "results": _store.search(q, top_k=top_k),
    }
