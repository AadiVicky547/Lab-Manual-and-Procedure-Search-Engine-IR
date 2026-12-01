"""Rank documents with the standard TF-IDF weighting formula."""

import math

from keyword_search.inverted_index import InvertedIndex
from phrase_search.preprocessing import (
    lowercase_text,
    remove_punctuation,
    tokenize_words,
)


class TFIDFRanker:
    """Calculate TF-IDF scores using an existing keyword inverted index."""

    def __init__(self, inverted_index: InvertedIndex) -> None:
        self.inverted_index = inverted_index
        self.document_count = inverted_index.get_document_count()

    def calculate_tf(self, term: str, document_id: str) -> float:
        """Return term frequency divided by the document's indexed length."""
        term_frequency = self.inverted_index.get_term_frequency(term, document_id)
        document_length = self.inverted_index.get_document_length(document_id)

        if document_length == 0:
            return 0.0
        return term_frequency / document_length

    def calculate_idf(self, term: str) -> float:
        """Return smoothed inverse document frequency for a term."""
        document_frequency = self.inverted_index.get_document_frequency(term)
        return math.log(
            (self.document_count + 1) / (document_frequency + 1)
        ) + 1

    def rank(self, query: str) -> list[dict[str, str | float]]:
        """Return matching documents ordered by score, then document ID."""
        normalized_query = lowercase_text(query)
        normalized_query = remove_punctuation(normalized_query)
        query_terms = sorted(set(tokenize_words(normalized_query)))

        if not query_terms:
            return []

        # Only documents containing at least one query term are candidates.
        candidate_documents = set()
        for term in query_terms:
            candidate_documents.update(self.inverted_index.get_documents(term))

        if not candidate_documents:
            return []

        results = []
        for document_id in candidate_documents:
            score = 0.0
            for term in query_terms:
                term_frequency = self.calculate_tf(term, document_id)
                if term_frequency > 0:
                    score += term_frequency * self.calculate_idf(term)

            results.append({"document_id": document_id, "score": score})

        return sorted(
            results,
            key=lambda result: (-result["score"], result["document_id"]),
        )
