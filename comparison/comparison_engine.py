"""Compare keyword and exact-phrase search results for the same query."""

from pathlib import Path

from keyword_search.search_engine import KeywordSearchEngine
from phrase_search.search_engine import PhraseSearchEngine


class SearchComparison:
    """Run both search engines and summarize their results and overlap."""

    def __init__(
        self,
        keyword_engine: KeywordSearchEngine,
        phrase_engine: PhraseSearchEngine,
    ) -> None:
        self.keyword_engine = keyword_engine
        self.phrase_engine = phrase_engine

    @classmethod
    def from_csv(cls, csv_path: str | Path) -> "SearchComparison":
        """Initialize both existing engines with the same CSV dataset."""
        keyword_engine = KeywordSearchEngine.from_csv(csv_path)
        phrase_engine = PhraseSearchEngine.from_csv(csv_path)
        return cls(keyword_engine, phrase_engine)

    def compare(self, query: str) -> dict[str, object]:
        """Return both result lists, counts, and ordered ID comparisons."""
        keyword_results = self.keyword_engine.search(query)
        phrase_results = self.phrase_engine.search(query)

        keyword_ids = [result["document_id"] for result in keyword_results]
        phrase_ids = [result["document_id"] for result in phrase_results]
        phrase_id_set = set(phrase_ids)
        keyword_id_set = set(keyword_ids)

        return {
            "query": query,
            "keyword_results": keyword_results,
            "phrase_results": phrase_results,
            "keyword_result_count": len(keyword_results),
            "phrase_result_count": len(phrase_results),
            "keyword_document_ids": keyword_ids,
            "phrase_document_ids": phrase_ids,
            # Keep each difference/overlap list in its source engine's order.
            "common_document_ids": [
                document_id for document_id in keyword_ids if document_id in phrase_id_set
            ],
            "keyword_only_document_ids": [
                document_id for document_id in keyword_ids if document_id not in phrase_id_set
            ],
            "phrase_only_document_ids": [
                document_id for document_id in phrase_ids if document_id not in keyword_id_set
            ],
        }
