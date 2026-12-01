"""A simple search interface that connects documents, index, and matcher."""

from pathlib import Path

from phrase_search.dataset_loader import load_documents
from phrase_search.phrase_matcher import PhraseMatcher
from phrase_search.positional_index import PositionalIndex


class PhraseSearchEngine:
    """Search lab documents for exact phrases and return their original data."""

    def __init__(self, documents: list[dict[str, str]]) -> None:
        """Build the positional index and matcher once for these documents."""
        self._documents_by_id = {
            document["document_id"]: document for document in documents
        }
        self.positional_index = PositionalIndex.from_documents(documents)
        self.phrase_matcher = PhraseMatcher(self.positional_index)

    @classmethod
    def from_csv(cls, csv_path: str | Path) -> "PhraseSearchEngine":
        """Load documents from a CSV file and prepare the search engine."""
        documents = load_documents(csv_path)
        return cls(documents)

    def search(self, query: str) -> list[dict[str, str]]:
        """Return original document records containing the exact phrase."""
        matching_ids = self.phrase_matcher.search(query)
        return [
            dict(self._documents_by_id[document_id])
            for document_id in matching_ids
            if document_id in self._documents_by_id
        ]
