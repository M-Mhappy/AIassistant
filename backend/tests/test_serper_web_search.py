import httpx

from app.pipeline.web_search import SearchResult, search_web, search_web_with_serper


class FakeSerperTransport(httpx.BaseTransport):
    def handle_request(self, request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert str(request.url) == "https://google.serper.dev/search"
        assert request.headers["X-API-KEY"] == "test-key"
        return httpx.Response(
            200,
            json={
                "organic": [
                    {
                        "title": "GitHub Trending Project",
                        "link": "https://github.com/example/project",
                        "snippet": "A popular project this week.",
                        "position": 1,
                    },
                    {
                        "title": "Duplicate URL",
                        "link": "https://github.com/example/project",
                        "snippet": "Duplicate should be ignored.",
                        "position": 2,
                    },
                    {
                        "title": "No Link",
                        "snippet": "Invalid result without link.",
                        "position": 3,
                    },
                ]
            },
        )


def test_search_web_with_serper_maps_organic_results_and_deduplicates_urls() -> None:
    client = httpx.Client(transport=FakeSerperTransport())

    results = search_web_with_serper(
        "近一周 GitHub 热点项目",
        api_key="test-key",
        client=client,
    )

    assert results == [
        SearchResult(
            title="GitHub Trending Project",
            url="https://github.com/example/project",
            snippet="A popular project this week.",
            query_source="近一周 GitHub 热点项目",
            position=1,
        )
    ]


def test_search_web_without_serper_key_keeps_mock_fallback(monkeypatch) -> None:
    monkeypatch.setattr("app.pipeline.web_search.config.SERPER_API_KEY", "")

    results = search_web("python fastapi backgroundtasks")

    assert results
    assert results[0].url.startswith("https://example.com/")
