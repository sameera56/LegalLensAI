from app.services.rag_service import LegalRAGService


def test_rag_service_returns_grounded_answer_with_citations():
    rag = LegalRAGService()
    rag.index_documents([
        {
            "id": "doc-1",
            "title": "Procedural fairness and liberty",
            "text": "The court emphasized procedural fairness and liberty as essential constitutional protections. Detention without a reasoned process raises serious concerns under Article 21.",
        },
        {
            "id": "doc-2",
            "title": "Due process obligations",
            "text": "The legal framework requires fair process before depriving a person of liberty and ensures reasoned judicial review.",
        },
    ])

    result = rag.answer_question("What does the law say about liberty and procedural fairness?", top_k=2)

    assert "procedural fairness" in result["answer"].lower()
    assert "article 21" in result["answer"].lower()
    assert result["citations"]
    assert result["citations"][0]["document_title"] == "Procedural fairness and liberty"
