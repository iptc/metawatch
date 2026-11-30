"""Byte-identical images within a site count once in scores.

Modelled on Die Republikein (2026-11-01 run): one AI-generated banner,
re-uploaded under a new URL for nine of twenty sampled articles.
"""

from pmd_crawler.dedupe import content_key, dedupe_images, rescore_sites


def _img(url, site="s", sha=None, size=2228631, score=0.0, status=200, c2pa=False, **kw):
    return {
        "site_id": site, "image_url": url, "image_url_hash": url,
        "content_sha256": sha, "http_status": status, "mime_type": "image/png",
        "file_size_bytes": size, "width": 1774, "height": 887,
        "has_exif": False, "has_iptc_iim": False, "has_iptc_xmp": False,
        "has_c2pa": c2pa, "c2pa_manifest_signer": None, "iptc_score": score, **kw,
    }


def _urls(imgs):
    return [i["image_url"] for i in imgs]


def test_same_hash_within_site_counts_once():
    imgs = [_img("a", sha="x"), _img("b", sha="x"), _img("c", sha="y")]
    assert _urls(dedupe_images(imgs)) == ["a", "c"]


def test_same_hash_on_different_sites_is_kept():
    imgs = [_img("a", site="s1", sha="x"), _img("b", site="s2", sha="x")]
    assert _urls(dedupe_images(imgs)) == ["a", "b"]


def test_hash_wins_over_shape():
    # Same size and dimensions but different bytes: not duplicates.
    imgs = [_img("a", sha="x"), _img("b", sha="y")]
    assert _urls(dedupe_images(imgs)) == ["a", "b"]


def test_legacy_rows_fall_back_to_exact_shape_and_metadata():
    imgs = [_img("a"), _img("b"), _img("c", size=2228632), _img("d", c2pa=True)]
    assert _urls(dedupe_images(imgs)) == ["a", "c", "d"]


def test_failed_or_sizeless_images_are_never_duplicates():
    assert content_key(_img("a", status=404)) is None
    assert content_key(_img("a", size=None)) is None
    imgs = [_img("a", status=404), _img("b", status=404)]
    assert _urls(dedupe_images(imgs)) == ["a", "b"]


def test_rescore_sites_uses_distinct_images():
    banner = [_img(f"b{i}", sha="banner", c2pa=True, score=0.0) for i in range(9)]
    photos = [_img(f"p{i}", sha=f"p{i}", score=50.0) for i in range(11)]
    all_imgs = banner + photos
    sites = [
        {"site_id": "s", "images_analysed": 20, "mean_iptc_score": 27.5},
        {"site_id": "blocked", "images_analysed": 0, "mean_iptc_score": 0.0},
    ]
    out = rescore_sites(sites, dedupe_images(all_imgs), all_imgs)
    s, blocked = out
    assert s["images_analysed"] == 12
    assert s["duplicate_images"] == 8
    assert s["mean_iptc_score"] == round(550 / 12, 2)
    assert blocked == {**sites[1], "duplicate_images": 0}
