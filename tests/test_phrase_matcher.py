from phrase_search.phrase_matcher import PhraseMatcher
from phrase_search.positional_index import PositionalIndex


def make_matcher():
    documents = [
        {
            "document_id": "D1",
            "title": "Exact phrase",
            "subject": "Networks",
            "content": "Sliding window supports file transfer protocol",
        },
        {
            "document_id": "D2",
            "title": "Words separated",
            "subject": "Networks",
            "content": "Sliding large window supports file safe transfer protocol",
        },
        {
            "document_id": "D3",
            "title": "Repeated words",
            "subject": "Networks",
            "content": "Very very reliable very useful",
        },
        {
            "document_id": "D4",
            "title": "Another match",
            "subject": "Networks",
            "content": "The sliding window is useful",
        },
        {
            "document_id": "D5",
            "title": "Wrong order",
            "subject": "Networks",
            "content": "Window sliding is not the same phrase",
        },
    ]
    return PhraseMatcher(PositionalIndex.from_documents(documents))


def test_exact_phrase_matches():
    assert make_matcher().search("sliding window") == ["D1", "D4"]


def test_words_present_but_not_adjacent_do_not_match():
    assert make_matcher().search("sliding window") == ["D1", "D4"]
    assert "D2" not in make_matcher().search("sliding window")


def test_words_in_wrong_order_do_not_match():
    assert make_matcher().search("window sliding") == ["D5"]


def test_three_word_phrase_requires_all_words_in_order():
    matcher = make_matcher()

    assert matcher.search("file transfer protocol") == ["D1"]
    assert matcher.search("file safe transfer") == ["D2"]


def test_repeated_query_terms_match_repeated_document_terms():
    assert make_matcher().search("very very") == ["D3"]


def test_unknown_term_returns_no_matches():
    assert make_matcher().search("sliding unicorn") == []


def test_empty_and_whitespace_queries_return_no_matches():
    matcher = make_matcher()

    assert matcher.search("") == []
    assert matcher.search("   \t ") == []


def test_results_include_all_matching_documents_in_deterministic_order():
    assert make_matcher().search("sliding window") == ["D1", "D4"]


def test_matching_is_case_insensitive():
    assert make_matcher().search("SLIDING WINDOW") == ["D1", "D4"]


def test_punctuation_is_normalized_using_project_preprocessing():
    matcher = make_matcher()

    assert matcher.search("sliding, window!") == ["D1", "D4"]
    assert matcher.search("file: transfer protocol") == ["D1"]
