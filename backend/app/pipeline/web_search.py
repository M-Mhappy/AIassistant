from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class SearchResult:
    title: str
    url: str
    snippet: str
    query_source: str


def search_web(query: str) -> list[SearchResult]:
    base = query.strip() or "general topic"
    slug = "-".join(base.lower().split())
    return [
        SearchResult(
            title=f"Mock result for {base}",
            url=f"https://example.com/search/{slug}",
            snippet=f"Mock snippet generated for query: {base}",
            query_source=query,
        )
    ]
