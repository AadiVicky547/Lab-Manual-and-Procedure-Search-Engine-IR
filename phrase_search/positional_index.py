"""Build and inspect a positional inverted index for lab documents."""

from pathlib import Path

from phrase_search.dataset_loader import load_documents
from phrase_search.preprocessing import (
    lowercase_text,
    remove_punctuation,
    tokenize_words,
)


class PositionalIndex:
    """Map each normalized term to document IDs and its word positions."""

    def __init__(self) -> None:
        # Example: {"tcp": {"D1": [0, 4]}}
        self._index: dict[str, dict[str, list[int]]] = {}

    @classmethod
    def from_documents(cls, documents: list[dict[str, str]]) -> "PositionalIndex":
        """Build an index from documents returned by the CSV loader."""
        positional_index = cls()

        for document in documents:
            document_id = document["document_id"]
            content = document["content"]
            normalized_content = lowercase_text(content)
            normalized_content = remove_punctuation(normalized_content)
            words = tokenize_words(normalized_content)

            for position, term in enumerate(words):
                term_postings = positional_index._index.setdefault(term, {})
                term_positions = term_postings.setdefault(document_id, [])
                term_positions.append(position)

        return positional_index

    @classmethod
    def from_csv(cls, csv_path: str | Path) -> "PositionalIndex":
        """Load the CSV dataset and build its positional index."""
        documents = load_documents(csv_path)
        return cls.from_documents(documents)

    def get_positions(self, term: str, document_id: str) -> list[int]:
        """Return the zero-based positions of a term in one document."""
        normalized_term = self._normalize_term(term)
        positions = self._index.get(normalized_term, {}).get(document_id, [])
        return list(positions)

    def get_documents(self, term: str) -> list[str]:
        """Return the IDs of documents containing the given term."""
        normalized_term = self._normalize_term(term)
        return list(self._index.get(normalized_term, {}).keys())

    def get_index(self) -> dict[str, dict[str, list[int]]]:
        """Return a copy of the complete index for inspection."""
        return {
            term: {
                document_id: list(positions)
                for document_id, positions in postings.items()
            }
            for term, postings in self._index.items()
        }

    @staticmethod
    def _normalize_term(term: str) -> str:
        """Apply the project's regular text preprocessing to a lookup term."""
        normalized_term = lowercase_text(term)
        normalized_term = remove_punctuation(normalized_term)
        words = tokenize_words(normalized_term)
        return words[0] if len(words) == 1 else ""
