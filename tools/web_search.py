"""Web search tool. Uses DuckDuckGo by default (no API key required).

Swap in Tavily/Bing/SerpAPI here later if you need higher-quality results —
the interface (`search(query, max_results) -> list[SearchResult]`) stays the same.
"""
from dataclasses import dataclass, asdict

from duckduckgo_search import DDGS


@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str

    def to_dict(self) -> dict:
        return asdict(self)


def search(query: str, max_results: int = 5) -> list[SearchResult]:
    """Run a web search and return structured results.

    Raises no exception on empty results — callers should handle an empty list
    (e.g. the Research Agent should note in its output that no sources were found).
    """
    results: list[SearchResult] = []
    try:
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                results.append(
                    SearchResult(
                        title=r.get("title", ""),
                        url=r.get("href", ""),
                        snippet=r.get("body", ""),
                    )
                )
    except Exception as e:
        # Network/tool failures shouldn't crash the agent graph — surface as zero results
        # and let the tracing layer capture the exception via the span's status.
        raise RuntimeError(f"web_search failed for query={query!r}: {e}") from e
    return results
