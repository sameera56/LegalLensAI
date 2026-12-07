from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.document import Document
from app.models.user import User
from app.services.auth_service import get_current_user
from app.services.document_service import DocumentProcessingError, extract_reasoning_steps, extract_text_from_file

router = APIRouter(prefix="/compare", tags=["compare"])

SAMPLE_DOCUMENTS = {
    "sample:demo_case.txt": ("Demo Case (fictional)", "demo_case.txt"),
    "sample:bail_arnesh_kumar_2014.txt": ("Arnesh Kumar v. State of Bihar (2014)", "bail_arnesh_kumar_2014.txt"),
    "sample:privacy_puttaswamy_2017.txt": ("Justice K.S. Puttaswamy v. Union of India (2017)", "privacy_puttaswamy_2017.txt"),
    "sample:consumer_ima_v_shantha_1995.txt": ("Indian Medical Association v. V.P. Shantha (1995)", "consumer_ima_v_shantha_1995.txt"),
    "sample:contract_satyabrata_ghose_1953.txt": ("Satyabrata Ghose v. Mugneeram Bangur (1953)", "contract_satyabrata_ghose_1953.txt"),
    "sample:family_shayara_bano_2017.txt": ("Shayara Bano v. Union of India (2017)", "family_shayara_bano_2017.txt"),
    "sample:environment_mc_mehta_oleum_1986.txt": ("M.C. Mehta v. Union of India (Oleum Gas Leak, 1986)", "environment_mc_mehta_oleum_1986.txt"),
}


@router.get("/samples")
def list_comparison_samples():
    return [
        {"id": sample_id, "file_name": title}
        for sample_id, (title, _) in SAMPLE_DOCUMENTS.items()
    ]


class CompareRequest(BaseModel):
    document_id_a: str
    document_id_b: str


@router.post("")
def compare_documents(
    payload: CompareRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.document_id_a == payload.document_id_b:
        raise HTTPException(status_code=400, detail="Choose two different documents to compare.")
    documents = []
    for document_id in (payload.document_id_a, payload.document_id_b):
        sample = SAMPLE_DOCUMENTS.get(document_id)
        if sample:
            title, file_name = sample
            file_path = Path(__file__).resolve().parents[4] / "data" / "sample_documents" / file_name
        else:
            document = db.query(Document).filter(
                Document.id == document_id,
                Document.user_id == current_user.id,
            ).first()
            if not document:
                raise HTTPException(status_code=404, detail="One or both documents were not found.")
            title = document.file_name
            file_path = Path(document.storage_path)
        try:
            text = extract_text_from_file(str(file_path))
        except (OSError, ValueError, DocumentProcessingError) as exc:
            raise HTTPException(status_code=422, detail="A comparison document could not be read.") from exc
        documents.append((title, extract_reasoning_steps(text)))

    categories = ["facts", "issues", "laws", "precedents", "reasoning", "conclusion"]
    comparison = {}
    for category in categories:
        left = documents[0][1].get(category, [])
        right = documents[1][1].get(category, [])
        normalize = lambda value: " ".join(value.lower().split()).strip(" .;,")
        right_by_normalized = {normalize(value): value for value in right}
        left_by_normalized = {normalize(value): value for value in left}
        shared_keys = left_by_normalized.keys() & right_by_normalized.keys()
        comparison[category] = {
            "shared_passages": [left_by_normalized[key] for key in sorted(shared_keys)],
            "only_in_first": [value for key, value in left_by_normalized.items() if key not in shared_keys],
            "only_in_second": [value for key, value in right_by_normalized.items() if key not in shared_keys],
        }

    return {
        "document_a": documents[0][0],
        "document_b": documents[1][0],
        "comparison_method": "Exact normalized passage overlap by extracted category",
        "limitations": "Different wording may express the same legal point. Treat this as a review aid, not a semantic or legal conclusion.",
        "categories": comparison,
    }
