"""robots.txt-only scan, for signals that don't need an article/image crawl.

Writes one row per site to ``data/robots/<date>.parquet``. The file's text is
kept, so a robots.txt signal proposed later can be read from past scans.
"""

from __future__ import annotations

import asyncio
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path

import httpx
import pyarrow as pa
import pyarrow.parquet as pq

from . import DEFAULT_HEADERS, webbotauth
from .config import Site
from .optout import parse_usage_ai_training, site_root

_SCHEMA = pa.schema([
    ("site_id", pa.string()),
    ("robots_url", pa.string()),
    ("fetched_at", pa.timestamp("us", tz="UTC")),
    ("http_status", pa.int64()),
    ("usage_ai_training", pa.string()),
    ("usage_ai_training_rules", pa.list_(pa.string())),
    ("robots_text", pa.string()),
])


@dataclass
class RobotsScanRow:
    site_id: str
    robots_url: str
    fetched_at: datetime
    http_status: int  # 0 when the request failed outright
    usage_ai_training: str | None = None  # as SiteRow.usage_ai_training
    usage_ai_training_rules: list[str] = field(default_factory=list)
    robots_text: str | None = None

    @property
    def readable(self) -> bool:
        """We know what the site says: it served robots.txt, or has none."""
        return self.http_status in (200, 404, 410)


async def scan_site(client: httpx.AsyncClient, site: Site) -> RobotsScanRow:
    url = site_root(site.url) + "robots.txt"
    status, text = 0, None
    for _ in range(2):  # one retry, for network failures only
        try:
            r = await client.get(url)
        except (httpx.HTTPError, httpx.InvalidURL):
            continue
        status = r.status_code
        text = r.text if status == 200 else None
        break
    verdict, rules = parse_usage_ai_training(text or "", site.url)
    return RobotsScanRow(site.id, url, datetime.now(UTC), status, verdict, rules, text)


async def scan_sites(sites: list[Site], concurrency: int) -> list[RobotsScanRow]:
    sem = asyncio.Semaphore(concurrency)
    async with httpx.AsyncClient(
        headers={**DEFAULT_HEADERS, "Accept-Encoding": "gzip"},
        timeout=15.0,
        follow_redirects=True,
        event_hooks=webbotauth.event_hooks(webbotauth.load_signer()),
    ) as client:
        async def one(site: Site) -> RobotsScanRow:
            async with sem:
                return await scan_site(client, site)

        return list(await asyncio.gather(*(one(s) for s in sites)))


def write_scan(path: Path, rows: list[RobotsScanRow]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    table = pa.Table.from_pylist([asdict(r) for r in rows], schema=_SCHEMA)
    pq.write_table(table, path, compression="zstd")
