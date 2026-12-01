from phrase_search.positional_index import PositionalIndex


def make_documents():
    return [
        {
            "document_id": "D1",
            "title": "TCP Notes",
            "subject": "Computer Networks",
            "content": "TCP uses a sliding window mechanism TCP",
        },
        {
            "document_id": "D2",
            "title": "Other Notes",
            "subject": "Computer Networks",
            "content": "Window and TCP practice",
        },
    ]


def test_positions_are_zero_based_and_repeated_terms_are_kept():
    index = PositionalIndex.from_documents(make_documents())

    assert index.get_positions("TCP", "D1") == [0, 6]
    assert index.get_positions("window", "D1") == [4]


def test_documents_for_term_include_all_matching_documents():
    index = PositionalIndex.from_documents(make_documents())

    assert index.get_documents("tcp") == ["D1", "D2"]


def test_unknown_term_and_unknown_document_return_empty_results():
    index = PositionalIndex.from_documents(make_documents())

    assert index.get_documents("missing") == []
    assert index.get_positions("tcp", "missing-document") == []


def test_complete_index_can_be_inspected_and_is_a_copy():
    index = PositionalIndex.from_documents(make_documents())
    full_index = index.get_index()

    assert full_index["tcp"] == {"D1": [0, 6], "D2": [2]}
    full_index["tcp"]["D1"].append(100)
    assert index.get_positions("tcp", "D1") == [0, 6]


def test_index_can_be_built_from_the_project_dataset():
    index = PositionalIndex.from_csv("data/lab_documents.csv")

    assert "1" in index.get_documents("sliding")
    assert index.get_positions("window", "1") == [5]
