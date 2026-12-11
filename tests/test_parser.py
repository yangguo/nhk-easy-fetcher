import pytest

from nhk_easy_fetcher.errors import FullContentUnavailable
from nhk_easy_fetcher.parser import parse_complete_article


def test_parser_keeps_ruby_and_builds_plain_and_reading_views(load_fixture) -> None:
    article = parse_complete_article(
        load_fixture("classic_complete.html"),
        source_url="https://news.web.nhk/news/easy/ne2026090512345/ne2026090512345.html",
    )
    assert article.title.plain == "漢字のニュース"
    assert article.paragraphs[0].plain == "漢字を読む。"
    assert article.paragraphs[0].with_readings == "漢字（かんじ）を読む。"
    assert article.article_id == "ne2026090512345"
    assert len(article.paragraphs) == 2


def test_parser_rejects_partial_page(load_fixture) -> None:
    with pytest.raises(FullContentUnavailable):
        parse_complete_article(
            load_fixture("next_partial.html"),
            source_url="https://news.web.nhk/news/easy/ne2026090512345/ne2026090512345.html",
        )


def test_parser_cleans_link_and_event_attributes_without_losing_ruby(load_fixture) -> None:
    html = load_fixture("classic_complete.html").replace(
        "<p>",
        '<p onclick="bad()"><a href="https://example.test" title="gloss">語</a>',
        1,
    )
    article = parse_complete_article(
        html,
        source_url="https://news.web.nhk/news/easy/ne2026090512345/ne2026090512345.html",
    )
    paragraph = article.paragraphs[0]
    assert paragraph.plain == "語漢字を読む。"
    assert paragraph.with_readings == "語漢字（かんじ）を読む。"
    assert '<a title="gloss">語</a>' in paragraph.html_with_ruby
    assert "<ruby>漢字<rt>かんじ</rt></ruby>" in paragraph.html_with_ruby
    assert "onclick=" not in paragraph.html_with_ruby
    assert "href=" not in paragraph.html_with_ruby
