"""Collapse byte-identical images within a site before scoring.

Publishers re-upload the same file under a new URL for every article in a
series: Die Republikein put one AI-generated "BKS: Bly ingelig" banner on
nine of the twenty articles sampled in the 2026-11-01 run, each copy at its
own CDN address. Counted per URL, that one file was 45 % of the site's
sample and put the site top of the C2PA ranking. Scores should describe the
publisher's images, so each distinct file counts once per site.

Identity is the SHA-256 of the image bytes (``content_sha256``, recorded
from the 2026-12 crawl on). Runs before that have no hash; for them two
images are taken as identical when MIME type, exact byte size, pixel
dimensions and every metadata result we scored agree. Exact byte size plus
identical metadata is a very strong signal on its own, and erring the other
way (keeping a true duplicate) is the status quo.

Duplicates across *different* sites are kept: two publishers running the
same agency photo is two publication decisions, each scored on its own.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping


def content_key(img: Mapping) -> tuple | None:
    """Identity of an image's content, or None when it can't be established.

    None (failed fetch, no size recorded) means "never a duplicate".
    """
    sha = img.get("content_sha256")
    if sha:
        return ("sha256", sha)
    if img.get("http_status") != 200 or not img.get("file_size_bytes"):
        return None
    return (
        "shape",
        img.get("mime_type"),
        img.get("file_size_bytes"),
        img.get("width"),
        img.get("height"),
        bool(img.get("has_exif")),
        bool(img.get("has_iptc_iim")),
        bool(img.get("has_iptc_xmp")),
        bool(img.get("has_c2pa")),
        img.get("c2pa_manifest_signer"),
        img.get("iptc_score"),
    )


def dedupe_images(images: Iterable[Mapping]) -> list:
    """Keep the first copy of each distinct image per site, in input order."""
    seen: set[tuple] = set()
    out = []
    for img in images:
        key = content_key(img)
        if key is not None:
            site_key = (img.get("site_id"), *key)
            if site_key in seen:
                continue
            seen.add(site_key)
        out.append(img)
    return out


def rescore_sites(sites: list[dict], distinct_images: list[Mapping],
                  all_images: list[Mapping]) -> list[dict]:
    """Recompute each site's ``images_analysed`` and ``mean_iptc_score``
    over distinct images, and record how many duplicates were set aside.

    Uses the same rule as the crawler: the mean is over HTTP-200 images,
    ``images_analysed`` counts every image row. Sites with no image rows
    (blocked, unreachable) are returned unchanged.
    """
    distinct_by_site: dict[str, list[Mapping]] = {}
    for img in distinct_images:
        distinct_by_site.setdefault(img["site_id"], []).append(img)
    total_by_site: dict[str, int] = {}
    for img in all_images:
        total_by_site[img["site_id"]] = total_by_site.get(img["site_id"], 0) + 1

    out = []
    for s in sites:
        imgs = distinct_by_site.get(s["site_id"])
        if not imgs:
            out.append({**s, "duplicate_images": 0})
            continue
        scores = [i["iptc_score"] for i in imgs if i.get("http_status") == 200]
        out.append({
            **s,
            "images_analysed": len(imgs),
            "mean_iptc_score": round(sum(scores) / len(scores), 2) if scores else 0.0,
            "duplicate_images": total_by_site[s["site_id"]] - len(imgs),
        })
    return out
