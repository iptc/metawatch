"""Several configured RSS feeds are merged, not treated as fallbacks.

Modelled on Die Republikein (2026-11): no site-wide feed, only section feeds.
Taking just the first configured feed (agriculture) gave a single-desk sample
in which nine of twenty images were the same reused banner.

No network: requests go through ``httpx.MockTransport``.
"""

from datetime import UTC, datetime, timedelta
from email.utils import format_datetime

import httpx
import pytest

from pmd_crawler import discovery
from pmd_crawler.config import DiscoveryConfig, SampleConfig, Site
from pmd_crawler.discovery import ArticleCandidate, interleave_feeds

RSS = {"content-type": "application/rss+xml"}


def _cand(url: str) -> ArticleCandidate:
    return ArticleCandidate(url=url, publication_date=None, title=None,
                            language=None, keywords=[], image_urls_from_sitemap=[])


def _urls(cands):
    return [c.url for c in cands]


def test_interleave_round_robins_and_caps():
    a = [_cand(f"https://x.example/a/{i}") for i in range(5)]
    b = [_cand(f"https://x.example/b/{i}") for i in range(2)]
    merged = interleave_feeds([a, b], max_articles=5)
    assert _urls(merged) == [
        "https://x.example/a/0", "https://x.example/b/0",
        "https://x.example/a/1", "https://x.example/b/1",
        "https://x.example/a/2",
    ]


def test_interleave_dedupes_cross_listed_story():
    a = [_cand("https://x.example/s/1"), _cand("https://x.example/a/2")]
    b = [_cand("https://x.example/s/1"), _cand("https://x.example/b/2")]
    merged = interleave_feeds([a, b], max_articles=10)
    assert _urls(merged) == [
        "https://x.example/s/1", "https://x.example/a/2", "https://x.example/b/2",
    ]


def test_interleave_empty():
    assert interleave_feeds([], max_articles=10) == []


def _feed(section: str, n: int) -> bytes:
    now = datetime.now(UTC)
    items = "".join(
        f"<item><title>{section} {i}</title>"
        f"<link>https://x.example/{section}/story-{section}-{i}</link>"
        f"<pubDate>{format_datetime(now - timedelta(hours=i))}</pubDate></item>"
        for i in range(n)
    )
    return f"<?xml version='1.0'?><rss version='2.0'><channel><title>{section}</title>{items}</channel></rss>".encode()


def _site(rss_urls, max_articles=6) -> Site:
    return Site(
        id="x", name="X", url="https://x.example/", country="XX",
        homepage="https://x.example/",
        discovery=DiscoveryConfig(strategy="rss", rss_urls=rss_urls),
        sample=SampleConfig(max_articles=max_articles),
    )


@pytest.fixture(autouse=True)
def _no_backoff(monkeypatch):
    monkeypatch.setattr(discovery, "_RSS_RETRY_BACKOFF_S", 0)


def _handler(request: httpx.Request) -> httpx.Response:
    path = request.url.path
    if path == "/robots.txt":
        return httpx.Response(200, text="User-agent: *\nAllow: /\n")
    if path == "/rssFeed/1":
        return httpx.Response(200, headers=RSS, content=_feed("landbou", 10))
    if path == "/rssFeed/2":
        return httpx.Response(200, headers=RSS, content=_feed("howe", 10))
    return httpx.Response(404)


async def test_discover_merges_all_configured_feeds():
    site = _site(["https://x.example/rssFeed/1", "https://x.example/rssFeed/2"])
    async with httpx.AsyncClient(transport=httpx.MockTransport(_handler)) as client:
        _robots, url, strategy, articles, err = await discovery.discover(client, site)
    assert strategy == "config:rss"
    assert url == "https://x.example/rssFeed/1"
    assert err is None
    assert len(articles) == 6
    sections = [a.url.split("/")[3] for a in articles]
    assert sections == ["landbou", "howe"] * 3


async def test_dead_feed_does_not_block_live_one():
    site = _site(["https://x.example/rssFeed/404", "https://x.example/rssFeed/2"])
    async with httpx.AsyncClient(transport=httpx.MockTransport(_handler)) as client:
        _robots, url, strategy, articles, err = await discovery.discover(client, site)
    assert strategy == "config:rss"
    assert url == "https://x.example/rssFeed/2"
    assert len(articles) == 6
    assert all("/howe/" in a.url for a in articles)
