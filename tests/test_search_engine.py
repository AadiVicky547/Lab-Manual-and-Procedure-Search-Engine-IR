import csv

from phrase_search.search_engine import PhraseSearchEngine


def write_documents(csv_path, documents):
    columns = ["document_id", "title", "subject", "content"]
    with csv_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(documents)


def sample_documents():
    return [
        {
            "document_id": "D2",
            "title": "Second match",
            "subject": "Computer Networks",
            "content": "The sliding window controls frame flow.",
        },
        {
            "document_id": "D1",
            "title": "First match",
            "subject": "Computer Networks",
            "content": "A sliding window protocol is demonstrated.",
        },
        {
            "document_id": "D3",
            "title": "Non-match",
            "subject": "Computer Networks",
            "content": "A sliding wide window is demonstrated.",
        },
    ]


def make_engine(tmp_path):
    csv_path = tmp_path / "documents.csv"
    write_documents(csv_path, sample_documents())
    return PhraseSearchEngine.from_csv(csv_path)


def test_engine_initializes_from_existing_dataset():
    engine = PhraseSearchEngine.from_csv("data/lab_documents.csv")

    assert len(engine.search("sliding window")) == 3


def test_search_returns_documents_with_phrase_matches(tmp_path):
    results = make_engine(tmp_path).search("sliding window")

    assert [document["document_id"] for document in results] == ["D1", "D2"]


def test_search_returns_no_results_when_phrase_is_not_found(tmp_path):
    assert make_engine(tmp_path).search("sliding unknown") == []


def test_empty_and_whitespace_queries_return_no_results(tmp_path):
    engine = make_engine(tmp_path)

    assert engine.search("") == []
    assert engine.search("   \t ") == []


def test_results_keep_all_original_document_fields_and_text(tmp_path):
    result = make_engine(tmp_path).search("sliding window")[0]

    assert result == {
        "document_id": "D1",
        "title": "First match",
        "subject": "Computer Networks",
        "content": "A sliding window protocol is demonstrated.",
    }


def test_multiple_results_are_returned_in_deterministic_order(tmp_path):
    engine = make_engine(tmp_path)

    assert [result["document_id"] for result in engine.search("sliding window")] == [
        "D1",
        "D2",
    ]


def test_repeated_searches_reuse_the_same_index_and_matcher(tmp_path):
    engine = make_engine(tmp_path)
    index_before_searches = engine.positional_index
    matcher_before_searches = engine.phrase_matcher

    first_result = engine.search("sliding window")
    second_result = engine.search("sliding window")

    assert first_result == second_result
    assert engine.positional_index is index_before_searches
    assert engine.phrase_matcher is matcher_before_searches
