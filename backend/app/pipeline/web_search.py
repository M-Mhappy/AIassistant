from __future__ import annotations

from dataclasses import dataclass

import httpx

from app import config


@dataclass(slots=True)
class SearchResult:
    title: str
    url: str
    snippet: str
    query_source: str
    position: int | None = None


def search_web(query: str) -> list[SearchResult]:
    if config.SERPER_API_KEY:
        return search_web_with_serper(query, api_key=config.SERPER_API_KEY)
    return search_web_mock(query)


def search_web_mock(query: str) -> list[SearchResult]:
    base = query.strip() or "general topic"
    slug = "-".join(base.lower().split())
    return [
        SearchResult(
            title=f"Mock result for {base}",
            url=f"https://example.com/search/{slug}",
            snippet=f"Mock snippet generated for query: {base}",
            query_source=query,
            position=1,
        )
    ]


def search_web_with_serper(
    query: str,
    *,
    api_key: str,
    client: httpx.Client | None = None,
) -> list[SearchResult]:
    owns_client = client is None
    http_client = client or httpx.Client(timeout=10.0)
    try:
        response = http_client.post(
            config.SERPER_SEARCH_URL,
            headers={
                "X-API-KEY": api_key,
                "Content-Type": "application/json",
            },
            json={
                "q": query,
                "gl": "cn",
                "hl": "zh-cn",
                "num": 10,
            },
        )
        response.raise_for_status()
        return _parse_serper_results(response.json(), query)
    finally:
        if owns_client:
            http_client.close()


def _parse_serper_results(payload: dict, query: str) -> list[SearchResult]:
    results: list[SearchResult] = []
    seen_urls: set[str] = set()
    for item in payload.get("organic", []):
        url = str(item.get("link", "")).strip()
        if not url or url in seen_urls:
            continue
        seen_urls.add(url)
        title = str(item.get("title", "")).strip() or url
        snippet = str(item.get("snippet", "")).strip()
        position = item.get("position")
        results.append(
            SearchResult(
                title=title,
                url=url,
                snippet=snippet,
                query_source=query,
                position=position if isinstance(position, int) else None,
            )
        )
    return results
