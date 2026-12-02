from datetime import datetime

import feedparser

import httpx

from worker.exceptions import FetchError


async def fetch_feed(url: str, client: httpx.AsyncClient | None = None) -> list[dict]:
    owns_client = client is None
    if owns_client:
        client = httpx.AsyncClient()
    try:
        response = await client.get(url, timeout=httpx.Timeout(10.0, connect=5.0))
        response.raise_for_status()
        feed = feedparser.parse(response.text)                 
    except httpx.HTTPError as err:
        raise FetchError(f"HTTP Exception for {url} - {err}") from err
    finally:
        if owns_client:
            await client.aclose()        

    return[
        {
            "title": entry.title,
            "url": entry.link,
            "content_full": entry.summary,
            "published_at": datetime(*entry.published_parsed[:6]) if entry.get("published_parsed") else None

        }
        for entry in feed.entries
    
    ]
