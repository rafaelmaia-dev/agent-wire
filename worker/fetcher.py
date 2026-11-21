from datetime import datetime

import feedparser

import httpx

from worker.exceptions import FetchError


async def fetch_feed(url: str) -> list[dict]:
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=httpx.Timeout(10.0, connect=5.0))
            response.raise_for_status()
        feed = feedparser.parse(response.text)                 
    except httpx.HTTPError as err:
        raise FetchError(f"HTTP Exception for {url} - {err}") from err

  
    return[
        {
            "title": entry.title,
            "url": entry.link,
            "content_full": entry.summary,
            "published_at": datetime(*entry.published_parsed[:6]) if entry.published_parsed else None

        }
        for entry in feed.entries
    
    ]
