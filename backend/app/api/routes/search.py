from fastapi import APIRouter, Query

from app.services.legal_search_service import rank_legal_matches

router = APIRouter(prefix="/search", tags=["search"])


@router.get("")
def search_cases(
    q: str = Query(..., description="Search by legal issue, case name, section, judge, or concept."),
    court: str | None = None,
    year: int | None = None,
):
    results = rank_legal_matches(q, top_k=5)

    if court:
        results = [item for item in results if court.lower() in item["court"].lower()]
    if year:
        results = [item for item in results if item["year"] == year]

    return {
        "query": q,
        "court": court,
        "year": year,
        "results": results,
    }
