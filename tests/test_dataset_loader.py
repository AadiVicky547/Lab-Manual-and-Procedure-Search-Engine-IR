import csv

import pytest

from phrase_search.dataset_loader import load_documents


def test_load_documents_returns_rows_as_dictionaries(tmp_path):
    csv_path = tmp_path / "documents.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(
            csv_file, fieldnames=["document_id", "title", "subject", "content"]
        )
        writer.writeheader()
        writer.writerow(
            {
                "document_id": "1",
                "title": "Network Basics",
                "subject": "Computer Networks",
                "content": "Learn about packets.",
            }
        )

    documents = load_documents(csv_path)

    assert len(documents) == 1
    assert documents[0]["document_id"] == "1"
    assert documents[0]["title"] == "Network Basics"
    assert documents[0]["subject"] == "Computer Networks"
    assert documents[0]["content"] == "Learn about packets."


def test_load_documents_rejects_missing_columns(tmp_path):
    csv_path = tmp_path / "wrong.csv"
    csv_path.write_text("title,content\nTitle,Text\n", encoding="utf-8")

    with pytest.raises(ValueError, match="CSV must contain these columns"):
        load_documents(csv_path)
