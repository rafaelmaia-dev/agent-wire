import httpx
import pytest

from worker.exceptions import FetchError
from worker.fetcher import fetch_feed


async def test_fetch_feed_raises_on_http_error() -> None:
    def handler_500(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, json={"text": "Internal Server Error"})

    transport = httpx.MockTransport(handler_500)
    async with httpx.AsyncClient(transport=transport) as client:
        with pytest.raises(FetchError):
            await fetch_feed("https://fake.com/rss", client=client)


async def test_fetch_feed_returns_articles_on_valid_rss() -> None:
    rss_xml = """<?xml version="1.0" encoding="UTF-8"?>
    <rss version="2.0">
        <channel>
            <item>
                <title>New AI Agent Released</title>
                <link>https://fake.com/ai-agent</link>
                <description>Full summary of the news.</description>
            </item>
        </channel>
    </rss>
    """

    def handler_200(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text=rss_xml)

    transport = httpx.MockTransport(handler_200)
    async with httpx.AsyncClient(transport=transport) as client:
        articles = await fetch_feed("https://fake.com/rss", client=client)

    assert len(articles) == 1
    assert articles[0] == {
        "title": "New AI Agent Released",
        "url": "https://fake.com/ai-agent",
        "content_full": "Full summary of the news.",
        "published_at": None,
    }
