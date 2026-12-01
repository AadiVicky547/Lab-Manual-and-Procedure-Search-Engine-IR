import csv

from keyword_search import KeywordSearchEngine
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
            "title": "Secondary manual",
            "subject": "Computer Networks",
            "content": "TCP UDP",
        },
        {
            "document_id": "D1",
            "title": "Primary manual",
            "subject": "Computer Networks",
            "content": "TCP TCP UDP",
        },
        {
            "document_id": "D3",
            "title": "UDP manual",
            "subject": "Computer Networks",
            "content": "UDP UDP",
        },
    ]


def make_engine(tmp_path):
    csv_path = tmp_path / "documents.csv"
    write_documents(csv_path, sample_documents())
    return KeywordSearchEngine.from_csv(csv_path)


def test_engine_initializes_from_existing_csv():
    engine = KeywordSearchEngine.from_csv("data/lab_documents.csv")

    assert engine.ranker.document_count == 42
    assert engine.inverted_index.get_document_count() == 42


def test_search_returns_documents_containing_query_terms(tmp_path):
    results = make_engine(tmp_path).search("tcp")

    assert [result["document_id"] for result in results] == ["D1", "D2"]


def test_results_follow_tfidf_ranking_order(tmp_path):
    results = make_engine(tmp_path).search("tcp")

    assert [result["document_id"] for result in results] == ["D1", "D2"]
    assert results[0]["score"] > results[1]["score"]


def test_original_document_fields_and_content_are_preserved(tmp_path):
    result = make_engine(tmp_path).search("tcp")[0]

    assert result["document_id"] == "D1"
    assert result["title"] == "Primary manual"
    assert result["subject"] == "Computer Networks"
    assert result["content"] == "TCP TCP UDP"
    assert isinstance(result["score"], float)


def test_empty_and_unknown_queries_return_no_results(tmp_path):
    engine = make_engine(tmp_path)

    assert engine.search("") == []
    assert engine.search("  \t ") == []
    assert engine.search("unlistedterm") == []


def test_search_handles_case_and_punctuation(tmp_path):
    engine = make_engine(tmp_path)

    assert engine.search("TCP!") == engine.search("tcp")


def test_phrase_search_behavior_remains_exact():
    phrase_engine = PhraseSearchEngine.from_csv("data/lab_documents.csv")
    matches = phrase_engine.search("sliding window")

    assert [document["document_id"] for document in matches] == ["1", "2", "4"]
    assert "3" not in [document["document_id"] for document in matches]
