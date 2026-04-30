import httpx

from app.pipeline.content_fetcher import fetch_and_clean


class HtmlTransport(httpx.BaseTransport):
    def handle_request(self, request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            headers={"content-type": "text/html; charset=utf-8"},
            text="""
            <html>
              <head><title>AI Search Report Source</title></head>
              <body>
                <nav>导航链接 首页 广告</nav>
                <article>
                  <h1>AI Search Report Source</h1>
                  <p>Serper search can provide relevant URLs for user research tasks.</p>
                  <p>Content extraction should keep article paragraphs for downstream summaries.</p>
                </article>
              </body>
            </html>
            """,
        )


class ErrorTransport(httpx.BaseTransport):
    def handle_request(self, request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("network unavailable", request=request)


def test_fetch_and_clean_extracts_title_and_article_text() -> None:
    client = httpx.Client(transport=HtmlTransport())

    content = fetch_and_clean("https://example.com/article", client=client)

    assert content.fetch_status == "success"
    assert content.fetch_error is None
    assert content.url == "https://example.com/article"
    assert content.title == "AI Search Report Source"
    assert "Serper search can provide relevant URLs" in content.text
    assert "downstream summaries" in content.text


def test_fetch_and_clean_returns_failed_content_on_network_error() -> None:
    client = httpx.Client(transport=ErrorTransport())

    content = fetch_and_clean("https://example.com/unavailable", client=client)

    assert content.fetch_status == "failed"
    assert content.text == ""
    assert "network unavailable" in str(content.fetch_error)
