from app.services.legal_search_service import (
    build_legal_context,
    count_party_cases,
    extract_case_parties,
    rank_legal_matches,
)


def test_rank_legal_matches_prioritizes_due_process_cases():
    results = rank_legal_matches("procedural fairness and prolonged incarceration", top_k=3)

    assert len(results) >= 2
    assert results[0]["case_name"] == "Hussainara Khatoon v. State of Bihar"
    assert results[0]["relevance"] >= 75
    assert "due process" in results[0]["why"].lower()


def test_build_legal_context_uses_source_grounding():
    context = build_legal_context(
        "What does the law say about liberty and procedural fairness?",
        [
            "The court emphasized procedural fairness and liberty as core constitutional protections.",
            "Detention without a reasoned process raises serious concerns under Article 21.",
        ],
    )

    assert "procedural fairness" in context["answer"].lower()
    assert context["sources"]
    assert "article 21" in context["answer"].lower()


def test_extract_case_parties_and_count_in_available_case_library():
    parties = extract_case_parties("State of Karnataka v. Rakesh Rao")

    assert parties == ["State of Karnataka", "Rakesh Rao"]
    assert count_party_cases("Rakesh Rao", [
        "State of Karnataka v. Rakesh Rao",
        "Rakesh Rao v. State of Karnataka",
        "Maneka Gandhi v. Union of India",
    ]) == 2


def test_uploaded_case_search_returns_matching_case_summaries():
    results = rank_legal_matches(
        "The court considered prolonged incarceration, liberty, procedural fairness, and Article 21.",
        top_k=4,
    )

    assert len(results) >= 2
    assert all(result["summary"] and result["matched_topics"] for result in results)
    assert all(result["source_url"].startswith("https://indiankanoon.org/search/") for result in results)
