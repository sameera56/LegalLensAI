from app.services.vector_store_service import LegalVectorStore


def test_vector_store_returns_semantically_related_document():
    store = LegalVectorStore()
    store.index_documents([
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

    results = store.search("judicial fairness and liberty protections", top_k=1)

    assert results
    assert results[0]["document_id"] == "doc-1"
    assert results[0]["score"] > 0.0
