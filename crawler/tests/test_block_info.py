"""Effective site status for sites whose discovery worked but yielded no images."""

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "_export_for_site_block",
    Path(__file__).resolve().parents[1] / "scripts" / "export_for_site.py",
)
assert _spec is not None and _spec.loader is not None
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
block_info = _mod.block_info


def _site(sid="x"):
    return {"site_id": sid, "status": "ok", "images_analysed": 0}


def _arts(*codes):
    return {"x": [{"http_status": c} for c in codes]}


def test_all_403_is_article_phase_block():
    assert block_info(_site(), _arts(*[403] * 10))[:2] == ("blocked", "article")


def test_final_3xx_counts_as_blocked():
    # Proceso Digital, 2026-12: Sucuri answers every article with a 307 JS
    # challenge that has no Location header, so httpx stops there.
    assert block_info(_site(), _arts(*[307] * 20))[:2] == ("blocked", "article")


def test_clean_fetches_without_images_are_no_images():
    assert block_info(_site(), _arts(*[200] * 10))[0] == "no_images"


def test_site_with_images_keeps_raw_status():
    s = {**_site(), "images_analysed": 5}
    assert block_info(s, _arts(*[403] * 10))[0] == "ok"
