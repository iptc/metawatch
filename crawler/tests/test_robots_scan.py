"""robots.txt-only scans: fetching, writing, and which run they apply to."""
from __future__ import annotations

import asyncio
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import httpx
import pyarrow.parquet as pq
import pytest

from pmd_crawler.robots_scan import scan_site, write_scan

_spec = importlib.util.spec_from_file_location(
    "export_for_site", Path(__file__).resolve().parents[1] / "scripts" / "export_for_site.py")
export_for_site = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(export_for_site)

ROBOTS = "User-agent: __usage_ai-training\nDisallow: /\n"


def _scan(handler):
    async def go():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            return await scan_site(client, SimpleNamespace(id="x", url="https://example.com/news/"))
    return asyncio.run(go())


def test_scan_reads_host_level_robots(tmp_path):
    row = _scan(lambda req: httpx.Response(200 if req.url.path == "/robots.txt" else 404, text=ROBOTS))
    assert (row.usage_ai_training, row.robots_text, row.readable) == ("disallow", ROBOTS, True)
    write_scan(tmp_path / "robots" / "s.parquet", [row])
    saved = pq.read_table(tmp_path / "robots" / "s.parquet").to_pylist()[0]
    assert saved["usage_ai_training_rules"] == ["Disallow: /"]


def test_scan_ignores_error_bodies_and_network_failures():
    row = _scan(lambda req: httpx.Response(403, text=ROBOTS))
    assert (row.usage_ai_training, row.robots_text, row.readable) == (None, None, False)

    def boom(req):
        raise httpx.ConnectError("no route")
    assert _scan(boom).http_status == 0


@pytest.mark.parametrize(("run", "expected"), [
    ("2026-11-01", None),          # superseded by the December run
    ("2026-12-01", "2026-12-20"),  # newest scan before January
    ("2027-01-01", None),          # older scans never override a newer crawl
])
def test_scan_applies_only_between_its_run_and_the_next(tmp_path, run, expected):
    for d in ("2026-12-15", "2026-12-20"):
        (tmp_path / f"{d}.parquet").touch()
    runs = [Path(d) for d in ("2026-11-01", "2026-12-01", "2027-01-01")]
    got = export_for_site.robots_scan_for_run(Path(run), runs, tmp_path)
    assert (got.stem if got else None) == expected
