import csv

from comparison import SearchComparison


def write_documents(csv_path, documents):
    columns = ["document_id", "title", "subject", "content"]
    with csv_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(documents)


def make_comparison(tmp_path):
    # Source order is intentionally different from both engines' result order.
    documents = [
        {
            "document_id": "D4",
            "title": "Reversed words",
            "subject": "Networks",
            "content": "window sliding",
        },
        {
            "document_id": "D2",
            "title": "Exact phrase two",
            "subject": "Networks",
            "content": "sliding window",
        },
        {
            "document_id": "D3",
            "title": "Separated words",
            "subject": "Networks",
            "content": "sliding large window",
        },
        {
            "document_id": "D1",
            "title": "Exact phrase one",
            "subject": "Networks",
            "content": "sliding window sliding window",
        },
    ]
    csv_path = tmp_path / "comparison_documents.csv"
    write_documents(csv_path, documents)
    return SearchComparison.from_csv(csv_path)


def test_comparison_runs_keyword_and_phrase_search(tmp_path):
    result = make_comparison(tmp_path).compare("sliding window")

    assert result["query"] == "sliding window"
    assert result["keyword_result_count"] == 4
    assert result["phrase_result_count"] == 2


def test_exact_phrase_matches_are_reported(tmp_path):
    result = make_comparison(tmp_path).compare("sliding window")

    assert result["phrase_document_ids"] == ["D1", "D2"]


def test_keyword_only_and_common_documents_are_reported(tmp_path):
    result = make_comparison(tmp_path).compare("sliding window")

    assert result["keyword_only_document_ids"] == ["D4", "D3"]
    assert result["common_document_ids"] == ["D1", "D2"]
    assert result["phrase_only_document_ids"] == []


def test_empty_and_unknown_queries_return_empty_result_lists(tmp_path):
    comparison = make_comparison(tmp_path)

    for query in ("", "   \t ", "unlisted word"):
        result = comparison.compare(query)
        assert result["keyword_results"] == []
        assert result["phrase_results"] == []
        assert result["keyword_document_ids"] == []
        assert result["phrase_document_ids"] == []
        assert result["common_document_ids"] == []
        assert result["keyword_only_document_ids"] == []
        assert result["phrase_only_document_ids"] == []


def test_comparison_preserves_each_engine_result_order(tmp_path):
    comparison = make_comparison(tmp_path)
    result = comparison.compare("sliding window")

    assert result["keyword_document_ids"] == ["D1", "D2", "D4", "D3"]
    assert result["phrase_document_ids"] == ["D1", "D2"]
    assert result["keyword_results"] == comparison.keyword_engine.search(
        "sliding window"
    )
    assert result["phrase_results"] == comparison.phrase_engine.search(
        "sliding window"
    )


def test_normal_single_term_query_can_return_keyword_only_results(tmp_path):
    result = make_comparison(tmp_path).compare("sliding")

    assert result["keyword_result_count"] == 4
    assert result["phrase_result_count"] == 0
    assert result["keyword_only_document_ids"] == result["keyword_document_ids"]


def test_from_csv_initializes_both_engines_from_project_dataset():
    comparison = SearchComparison.from_csv("data/lab_documents.csv")
    result = comparison.compare("sliding window")

    assert result["phrase_document_ids"] == ["1", "2", "4"]
    assert result["phrase_result_count"] == 3
