from __future__ import annotations

from dataclasses import dataclass
from html.parser import HTMLParser

import httpx

try:
    import trafilatura
except ModuleNotFoundError:  # pragma: no cover - depends on local optional install
    trafilatura = None


@dataclass(slots=True)
class FetchedContent:
    url: str
    title: str
    text: str
    fetch_status: str = "success"
    fetch_error: str | None = None


def fetch_and_clean(url: str, *, client: httpx.Client | None = None) -> FetchedContent:
    clean_url = url.strip() or "https://example.com"
    owns_client = client is None
    http_client = client or httpx.Client(
        timeout=10.0,
        follow_redirects=True,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0 Safari/537.36"
            )
        },
    )
    try:
        response = http_client.get(clean_url)
        response.raise_for_status()
        html = response.text
        title = _extract_title(html) or f"Content from {clean_url}"
        text = _extract_text(html, clean_url)
        if not text:
            return FetchedContent(
                url=clean_url,
                title=title,
                text="",
                fetch_status="failed",
                fetch_error="No readable content extracted",
            )
        return FetchedContent(url=clean_url, title=title, text=text)
    except Exception as exc:
        return FetchedContent(
            url=clean_url,
            title=f"Content from {clean_url}",
            text="",
            fetch_status="failed",
            fetch_error=str(exc),
        )
    finally:
        if owns_client:
            http_client.close()


def _extract_text(html: str, url: str) -> str:
    if trafilatura is not None:
        extracted = trafilatura.extract(
            html,
            url=url,
            include_comments=False,
            include_tables=False,
            favor_precision=True,
        )
        if extracted and extracted.strip():
            return extracted.strip()
    return _FallbackTextParser.extract(html)


def _extract_title(html: str) -> str:
    return _TitleParser.extract(html).strip()


class _TitleParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._in_title = False
        self.parts: list[str] = []

    @classmethod
    def extract(cls, html: str) -> str:
        parser = cls()
        parser.feed(html)
        return " ".join(part.strip() for part in parser.parts if part.strip())

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag.lower() == "title":
            self._in_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.parts.append(data)


class _FallbackTextParser(HTMLParser):
    SKIP_TAGS = {"script", "style", "nav", "footer", "header", "aside"}

    def __init__(self) -> None:
        super().__init__()
        self._skip_depth = 0
        self.parts: list[str] = []

    @classmethod
    def extract(cls, html: str) -> str:
        parser = cls()
        parser.feed(html)
        return "\n".join(part.strip() for part in parser.parts if part.strip())

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag.lower() in self.SKIP_TAGS:
            self._skip_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in self.SKIP_TAGS and self._skip_depth:
            self._skip_depth -= 1

    def handle_data(self, data: str) -> None:
        text = data.strip()
        if self._skip_depth == 0 and len(text) >= 20:
            self.parts.append(text)
