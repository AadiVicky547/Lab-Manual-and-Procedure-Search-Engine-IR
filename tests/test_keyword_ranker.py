import math

import pytest

from keyword_search.inverted_index import InvertedIndex
from keyword_search.ranker import TFIDFRanker


def make_index():
    # D2 is deliberately first to check that ties do not depend on input order.
    documents = [
        {
            "document_id": "D2",
            "title": "Second",
            "subject": "Networks",
            "content": "red blue",
        },
        {
            "document_id": "D1",
            "title": "First",
            "subject": "Networks",
            "content": "red red blue",
        },
        {
            "document_id": "D3",
            "title": "Green",
            "subject": "Networks",
            "content": "green green green",
        },
        {
            "document_id": "D4",
            "title": "Empty content",
            "subject": "Networks",
            "content": "",
        },
    ]
    return InvertedIndex.from_documents(documents)


def make_ranker():
    return TFIDFRanker(make_index())


def test_idf_uses_the_smoothed_formula_and_all_documents():
    ranker = make_ranker()

    # N=4, df(red)=2: log((4 + 1) / (2 + 1)) + 1.
    assert ranker.calculate_idf("red") == pytest.approx(math.log(5 / 3) + 1)
    # The empty document still counts in N; df(green)=1.
    assert ranker.calculate_idf("green") == pytest.approx(math.log(5 / 2) + 1)


def test_normalized_tf_uses_frequency_divided_by_document_length():
    ranker = make_ranker()

    assert ranker.calculate_tf("red", "D1") == pytest.approx(2 / 3)
    assert ranker.calculate_tf("blue", "D1") == pytest.approx(1 / 3)
    assert ranker.calculate_tf("red", "D4") == 0.0


def test_controlled_query_has_expected_tfidf_score():
    ranker = make_ranker()

    results = ranker.rank("red")
    expected_idf = math.log(5 / 3) + 1

    assert results[0] == {
        "document_id": "D1",
        "score": pytest.approx((2 / 3) * expected_idf),
    }
    assert results[1] == {
        "document_id": "D2",
        "score": pytest.approx((1 / 2) * expected_idf),
    }


def test_higher_normalized_relevant_frequency_gets_higher_score():
    results = make_ranker().rank("red")

    assert results[0]["document_id"] == "D1"
    assert results[0]["score"] > results[1]["score"]


def test_unknown_query_terms_are_ignored_and_no_matches_are_empty():
    ranker = make_ranker()

    assert [item["document_id"] for item in ranker.rank("red unknown")] == [
        "D1",
        "D2",
    ]
    assert ranker.rank("unknown") == []


def test_empty_and_whitespace_queries_return_empty_results():
    ranker = make_ranker()

    assert ranker.rank("") == []
    assert ranker.rank("  \t ") == []


def test_repeated_query_terms_are_counted_once():
    ranker = make_ranker()

    assert ranker.rank("red red") == ranker.rank("red")


def test_results_sort_by_score_and_then_document_id():
    ranker = make_ranker()

    red_results = ranker.rank("red")
    assert [item["document_id"] for item in red_results] == ["D1", "D2"]

    tie_documents = [
        {
            "document_id": "D2",
            "title": "Second",
            "subject": "Networks",
            "content": "red blue",
        },
        {
            "document_id": "D1",
            "title": "First",
            "subject": "Networks",
            "content": "red blue",
        },
    ]
    tied_results = TFIDFRanker(
        InvertedIndex.from_documents(tie_documents)
    ).rank("red blue")
    assert [item["document_id"] for item in tied_results] == ["D1", "D2"]
    assert tied_results[0]["score"] == pytest.approx(tied_results[1]["score"])


def test_ranking_does_not_mutate_the_underlying_index():
    index = make_index()
    original_index = index.get_index()
    original_lengths = {
        document_id: index.get_document_length(document_id)
        for document_id in ["D1", "D2", "D3", "D4"]
    }

    TFIDFRanker(index).rank("red blue green")

    assert index.get_index() == original_index
    assert {
        document_id: index.get_document_length(document_id)
        for document_id in original_lengths
    } == original_lengths
