from app.services.retrieval_service import LegalRetrievalService


def test_retrieval_service_returns_grounded_chunks():
    service = LegalRetrievalService()
    service.index_documents([
        {
            "id": "doc-1",
            "title": "Procedural fairness",
            "text": "The court emphasized procedural fairness and liberty as essential constitutional protections. Detention without a reasoned process raises serious concerns under Article 21.",
        },
        {
            "id": "doc-2",
            "title": "Contract interpretation",
            "text": "The parties agreed that a written contract governs the obligations of each side.",
        },
    ])

    results = service.search("liberty and procedural fairness under article 21", top_k=2)

    assert results
    assert results[0]["document_id"] == "doc-1"
    assert "procedural fairness" in results[0]["content"].lower()
    assert results[0]["score"] > 0.1


def test_retrieval_service_supports_semantic_vector_search():
    service = LegalRetrievalService()
    service.index_documents([
        {
            "id": "doc-1",
            "title": "Due process safeguards",
            "text": "The court held that fair procedure and reasoned review are essential before depriving a person of liberty.",
        },
        {
            "id": "doc-2",
            "title": "Contract dispute",
            "text": "The parties disputed the wording and enforceability of commercial obligations under the agreement.",
        },
    ])

    results = service.semantic_search("judicial fairness and liberty protections", top_k=1)

    assert results
    assert results[0]["document_id"] == "doc-1"
    assert results[0]["score"] > 0.15
