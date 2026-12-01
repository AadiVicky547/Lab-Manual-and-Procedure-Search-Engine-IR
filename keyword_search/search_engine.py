"""A search interface that returns original documents in TF-IDF order."""

from pathlib import Path

from keyword_search.inverted_index import InvertedIndex
from keyword_search.ranker import TFIDFRanker
from phrase_search.dataset_loader import load_documents


class KeywordSearchEngine:
    """Connect the keyword index and TF-IDF ranker for document search."""

    def __init__(self, documents: list[dict[str, str]]) -> None:
        """Build the index and ranker once for the supplied documents."""
        self._documents_by_id = {
            document["document_id"]: document for document in documents
        }
        self.inverted_index = InvertedIndex.from_documents(documents)
        self.ranker = TFIDFRanker(self.inverted_index)

    @classmethod
    def from_csv(cls, csv_path: str | Path) -> "KeywordSearchEngine":
        """Load the CSV documents and prepare the keyword search engine."""
        documents = load_documents(csv_path)
        return cls(documents)

    def search(self, query: str) -> list[dict[str, str | float]]:
        """Return original document fields with their TF-IDF score."""
        ranked_documents = self.ranker.rank(query)
        results = []

        for ranked_document in ranked_documents:
            document_id = ranked_document["document_id"]
            document = self._documents_by_id.get(document_id)
            if document is None:
                continue

            result: dict[str, str | float] = dict(document)
            result["score"] = ranked_document["score"]
            results.append(result)

        return results
