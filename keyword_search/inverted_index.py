"""A simple term-frequency inverted index for document content."""

from pathlib import Path

from phrase_search.dataset_loader import load_documents
from phrase_search.preprocessing import (
    lowercase_text,
    remove_punctuation,
    tokenize_words,
)


class InvertedIndex:
    """Map normalized terms to documents and their term frequencies."""

    def __init__(self) -> None:
        # Example: {"tcp": {"D1": 2, "D2": 1}}
        self._index: dict[str, dict[str, int]] = {}
        self._document_lengths: dict[str, int] = {}

    @classmethod
    def from_documents(cls, documents: list[dict[str, str]]) -> "InvertedIndex":
        """Build the index from document dictionaries returned by the loader."""
        inverted_index = cls()

        for document in documents:
            document_id = str(document["document_id"])
            content = document["content"]
            normalized_content = lowercase_text(content)
            normalized_content = remove_punctuation(normalized_content)
            terms = tokenize_words(normalized_content)

            inverted_index._document_lengths[document_id] = len(terms)

            for term in terms:
                term_postings = inverted_index._index.setdefault(term, {})
                term_postings[document_id] = term_postings.get(document_id, 0) + 1

        return inverted_index

    @classmethod
    def from_csv(cls, csv_path: str | Path) -> "InvertedIndex":
        """Load documents from a CSV file and build the index."""
        documents = load_documents(csv_path)
        return cls.from_documents(documents)

    def get_documents(self, term: str) -> list[str]:
        """Return the sorted IDs of documents containing a term."""
        normalized_term = self._normalize_term(term)
        return sorted(self._index.get(normalized_term, {}).keys())

    def get_term_frequency(self, term: str, document_id: str) -> int:
        """Return how many times a term occurs in a document."""
        normalized_term = self._normalize_term(term)
        postings = self._index.get(normalized_term, {})
        return postings.get(str(document_id), 0)

    def get_document_frequency(self, term: str) -> int:
        """Return the number of documents containing a term."""
        normalized_term = self._normalize_term(term)
        return len(self._index.get(normalized_term, {}))

    def get_document_length(self, document_id: str) -> int:
        """Return the number of normalized content terms in a document."""
        return self._document_lengths.get(str(document_id), 0)

    def get_document_count(self) -> int:
        """Return the number of indexed documents, including empty documents."""
        return len(self._document_lengths)

    def get_index(self) -> dict[str, dict[str, int]]:
        """Return a sorted copy of all term postings and frequencies."""
        return {
            term: dict(sorted(postings.items()))
            for term, postings in sorted(self._index.items())
        }

    @staticmethod
    def _normalize_term(term: str) -> str:
        """Normalize one lookup term with the shared project helpers."""
        normalized_term = lowercase_text(term)
        normalized_term = remove_punctuation(normalized_term)
        terms = tokenize_words(normalized_term)
        return terms[0] if len(terms) == 1 else ""
