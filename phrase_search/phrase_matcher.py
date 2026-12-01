"""Find exact, consecutive phrases using an existing positional index."""

from phrase_search.positional_index import PositionalIndex
from phrase_search.preprocessing import (
    lowercase_text,
    remove_punctuation,
    tokenize_words,
)


class PhraseMatcher:
    """Search an existing positional index for exact phrases."""

    def __init__(self, positional_index: PositionalIndex) -> None:
        self.positional_index = positional_index

    def search(self, phrase: str) -> list[str]:
        """Return document IDs containing all phrase words consecutively."""
        normalized_phrase = lowercase_text(phrase)
        normalized_phrase = remove_punctuation(normalized_phrase)
        query_terms = tokenize_words(normalized_phrase)

        # Phrase matching is defined for at least two words.
        if len(query_terms) < 2:
            return []

        # Intersect the postings lists so only documents with every term
        # need to be checked for consecutive positions.
        candidate_documents = set(self.positional_index.get_documents(query_terms[0]))
        for term in query_terms[1:]:
            candidate_documents.intersection_update(
                self.positional_index.get_documents(term)
            )

        matching_documents = []
        for document_id in sorted(candidate_documents):
            first_term_positions = self.positional_index.get_positions(
                query_terms[0], document_id
            )
            matching_starts = set(first_term_positions)

            for offset, term in enumerate(query_terms[1:], start=1):
                term_positions = set(
                    self.positional_index.get_positions(term, document_id)
                )
                matching_starts = {
                    start
                    for start in matching_starts
                    if start + offset in term_positions
                }
                if not matching_starts:
                    break

            if matching_starts:
                matching_documents.append(document_id)

        return matching_documents
