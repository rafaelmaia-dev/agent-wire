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
    assert validate_article_url(" https://anthropic.com/news ") == "https://anthropic.com/news"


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

