from keyword_search.inverted_index import InvertedIndex


def sample_documents():
    return [
        {
            "document_id": "D1",
            "title": "TCP Manual",
            "subject": "Networks",
            "content": "TCP tcp uses a sliding window.",
        },
        {
            "document_id": "D2",
            "title": "Second Manual",
            "subject": "Networks",
            "content": "TCP uses UDP.",
        },
    ]


def make_index():
    return InvertedIndex.from_documents(sample_documents())


def test_index_can_be_built_from_existing_csv():
    index = InvertedIndex.from_csv("data/lab_documents.csv")

    assert index.get_document_length("1") > 0
    assert "1" in index.get_documents("sliding")


def test_term_maps_to_documents_containing_it():
    assert make_index().get_documents("tcp") == ["D1", "D2"]


def test_repeated_term_frequency_is_counted():
    assert make_index().get_term_frequency("tcp", "D1") == 2
    assert make_index().get_term_frequency("tcp", "D2") == 1


def test_document_frequency_counts_documents_not_occurrences():
    index = make_index()

    assert index.get_document_frequency("tcp") == 2
    assert index.get_document_frequency("sliding") == 1


def test_document_length_counts_content_tokens_only():
    index = make_index()

    assert index.get_document_length("D1") == 6
    assert index.get_document_length("D2") == 3
    assert index.get_documents("manual") == []


def test_unknown_terms_and_document_ids_return_zero_or_empty():
    index = make_index()

    assert index.get_documents("unknown") == []
    assert index.get_term_frequency("unknown", "D1") == 0
    assert index.get_term_frequency("tcp", "missing") == 0
    assert index.get_document_frequency("unknown") == 0
    assert index.get_document_length("missing") == 0


def test_indexing_is_case_insensitive():
    index = make_index()

    assert index.get_term_frequency("TCP", "D1") == 2
    assert index.get_documents("Tcp") == ["D1", "D2"]


def test_punctuation_is_normalized_using_shared_preprocessing():
    documents = [
        {
            "document_id": "D1",
            "title": "Ignored",
            "subject": "Ignored",
            "content": "TCP/IP, routing!",
        }
    ]
    index = InvertedIndex.from_documents(documents)

    assert index.get_term_frequency("tcp", "D1") == 1
    assert index.get_term_frequency("ip", "D1") == 1
    assert index.get_term_frequency("routing", "D1") == 1
    assert index.get_document_length("D1") == 3


def test_complete_index_inspection_returns_a_safe_copy():
    index = make_index()
    full_index = index.get_index()

    assert full_index["tcp"] == {"D1": 2, "D2": 1}
    full_index["tcp"]["D1"] = 100
    full_index["new-term"] = {"D1": 1}

    assert index.get_term_frequency("tcp", "D1") == 2
    assert "new-term" not in index.get_index()
