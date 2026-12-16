from urllib.parse import urlparse

import html

import nh3


def validate_article_url(url: str) -> str:
    clean_url = url.strip()
    url_parse = urlparse(clean_url)
    if url_parse.scheme not in ("https", "http") or url_parse.netloc in ("", "www."):
        raise ValueError(f"Invalid URL: {clean_url}")
    return clean_url


def clean_html(raw_html: str) -> str:
    raw_html = nh3.clean(raw_html, tags=set())
    raw_html = html.unescape(raw_html).strip()
    return raw_html


def parse_article(raw_article: dict) -> dict:
    url = validate_article_url(raw_article.get("url") or "")
    title = clean_html(raw_article.get("title") or "")[:500]
    if not title:
        raise ValueError("Article title cannot be empty!")

    content = clean_html(raw_article.get("content_full") or "")

    return {
        "url": url,
        "title": title,
        "content_full": content,
        "published_at": raw_article.get("published_at")
    }
