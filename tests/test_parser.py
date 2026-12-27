import pytest

from worker.parser import clean_html, parse_article, validate_article_url


@pytest.mark.parametrize(
    "bad_url",
    [
        "javascript:alert(1)",
        "file:///etc/passwd",
        "ftp://x.com",
        "",
        "https://www.",
    ],
)
def test_validate_article_url_rejects_invalid(bad_url: str) -> None:
    with pytest.raises(ValueError):
        validate_article_url(bad_url)


def test_validate_article_url_accepts_valid() -> None:
    assert validate_article_url(
        " https://anthropic.com/news ") == "https://anthropic.com/news"


@pytest.mark.parametrize(
    "raw_html, expected",
    [
        (" &nbsp;<b>Claude &amp; Codex</b><script>alert(1)</script> ", "Claude & Codex"),
        ("<script>steal()</script>Clean text", "Clean text"),
        ("<p>AT&amp;T &nbsp;</p>", "AT&T"),
        ("", ""),
    ],
)
def test_clean_html(raw_html: str, expected: str) -> None:
    assert clean_html(raw_html) == expected


def test_parse_article_sanitizes_fields() -> None:
    # Arrange
    raw_article = {
        "url": " https://anthropic.com/news?a=1&b=2 ",
        "title": " &nbsp;<b>Claude &amp; Codex</b><script>alert(1)</script> ",
        "content_full": "<p>New MCP support &nbsp;</p><script>steal()</script>",
        "published_at": None,
    }

    # Act
    result = parse_article(raw_article)

    # Assert
    assert result == {
        "url": "https://anthropic.com/news?a=1&b=2",
        "title": "Claude & Codex",
        "content_full": "New MCP support",
        "published_at": None,
    }


def test_parse_article_truncates_long_title() -> None:
    # Arrange
    raw_article = {
        "url": "https://anthropic.com/news",
        "title": "A" * 600,
        "content_full": "Short content",
    }

    # Act
    result = parse_article(raw_article)

    # Assert
    assert len(result["title"]) == 500


def test_parse_article_rejects_empty_title() -> None:
    # Arrange
    raw_article = {
        "url": "https://anthropic.com/news",
        "title": "<script>alert(1)</script>",
        "content_full": "Valid content",
    }

    # Act & Assert
    with pytest.raises(ValueError):
        parse_article(raw_article)

