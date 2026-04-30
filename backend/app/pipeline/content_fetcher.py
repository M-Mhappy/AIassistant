from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class FetchedContent:
    url: str
    title: str
    text: str


def fetch_and_clean(url: str) -> FetchedContent:
    clean_url = url.strip() or "https://example.com"
    title = f"Content from {clean_url}"
    text = "This is mock cleaned content for pipeline integration."
    return FetchedContent(url=clean_url, title=title, text=text)
