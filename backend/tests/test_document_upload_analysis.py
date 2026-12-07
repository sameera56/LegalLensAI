from io import BytesIO

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from starlette.datastructures import UploadFile

from app.api.routes.documents import upload_document
from app.core.config import settings
from app.database.database import Base
from app.models.user import User


def test_upload_returns_summary_parties_case_counts_and_similar_cases(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path / 'upload.db'}")
    Base.metadata.create_all(engine)
    monkeypatch.setattr(settings, "file_upload_dir", str(tmp_path / "uploads"))
    text = (
        "State of Karnataka v. Rakesh Rao\n"
        "Court: High Court of Karnataka\n"
        "Date: 2025\n\n"
        "This case concerns prolonged incarceration and procedural fairness. "
        "The court considered liberty, detention, and the protections under Article 21. "
        "The petition was allowed and the detention order was quashed."
    )

    with Session(engine) as db:
        user = User(
            email="demo@example.com",
            full_name="Demo User",
            password_hash="not-used",
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        result = upload_document(
            file=UploadFile(filename="demo_case.txt", file=BytesIO(text.encode("utf-8"))),
            current_user=user,
            db=db,
        )

    assert result["case_name"] == "State of Karnataka v. Rakesh Rao"
    assert result["summary"]
    assert {party["name"]: party["case_count"] for party in result["parties"]} == {
        "State of Karnataka": 1,
        "Rakesh Rao": 1,
    }
    assert result["case_count_scope"] == "Built-in demo precedents and your uploaded cases"
    assert result["similar_cases"]
    assert all(case["summary"] and case["matched_topics"] for case in result["similar_cases"])
    assert result["analysis"]["facts"]
    assert result["analysis"]["laws"]
    assert result["analysis"]["conclusion"]
    assert all(
        isinstance(result["analysis"][step], list)
        for step in ("facts", "issues", "laws", "precedents", "reasoning", "conclusion")
    )

    engine.dispose()
