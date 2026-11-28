"""One-off: back-fill dst_c2pa_tree / c2pa_ai_level into an existing run.

Runs crawled before provenance-tree reading (iptc/metawatch#11) have no
``dst_c2pa_tree`` or ``c2pa_ai_level`` columns, so AI declared only by an
ingredient's manifest (Photoshop Generative Expand, kurdistan24's
componentOf ingredients) is invisible for them.

This re-fetches each C2PA image of the run with the current crawler code
and fills ONLY those two columns, and only where the image is demonstrably
the same as at crawl time: same file size, same signer, and the same
active-manifest digitalSourceTypes. Every other column is left exactly as
crawled — in particular validation state, which depends on when it is
checked (certificates expire), is never overwritten. Rows that don't match,
fail to fetch, or have no C2PA keep null.

Used once, on 2026-11-28, for data/runs/2026-11-01 (the only run before
#11). Kept in the repo so the edit to that run is reproducible/auditable.

    .venv/bin/python crawler/scripts/backfill_c2pa_tree.py data/runs/2026-11-01
"""
from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

import httpx
import pyarrow as pa
import pyarrow.parquet as pq

from pmd_crawler.images import ExifPool, fetch_and_analyse

USER_AGENT = "Mozilla/5.0 (compatible; metawatch-backfill; +https://metawatch.iptc.org/about/)"


async def _recheck(rows: list[dict]) -> dict[int, tuple[list[str], str]]:
    """Return {row_index: (dst_c2pa_tree, c2pa_ai_level)} for rows that still match."""
    out: dict[int, tuple[list[str], str]] = {}
    sem = asyncio.Semaphore(6)
    async with ExifPool() as pool, httpx.AsyncClient(headers={"User-Agent": USER_AGENT}) as client:
        async def one(idx: int, row: dict) -> None:
            async with sem:
                r = await fetch_and_analyse(client, row["image_url"], pool)
            same = (
                r.http_status == 200
                and r.has_c2pa
                and r.file_size_bytes == row["file_size_bytes"]
                and r.c2pa_manifest_signer == row["c2pa_manifest_signer"]
                and list(r.dst_c2pa) == list(row["dst_c2pa"] or [])
            )
            status = "filled" if same else "skipped (changed or unavailable)"
            print(f"{row['site_id']:24} {status:34} level={r.c2pa_ai_level}  {row['image_url']}")
            if same:
                out[idx] = (list(r.dst_c2pa_tree), r.c2pa_ai_level)

        await asyncio.gather(*[one(i, row) for i, row in rows])
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    path = args.run_dir / "images.parquet"
    pf = pq.ParquetFile(path)
    table = pf.read()
    if "dst_c2pa_tree" in table.column_names or "c2pa_ai_level" in table.column_names:
        raise SystemExit(f"{path} already has tree columns; nothing to back-fill")
    compression = pf.metadata.row_group(0).column(0).compression.lower()

    records = table.select(
        ["site_id", "image_url", "has_c2pa", "file_size_bytes", "c2pa_manifest_signer", "dst_c2pa"]
    ).to_pylist()
    c2pa_rows = [(i, r) for i, r in enumerate(records) if r["has_c2pa"]]
    filled = asyncio.run(_recheck(c2pa_rows))
    print(f"\n{len(filled)} of {len(c2pa_rows)} C2PA rows filled; {table.num_rows} rows total")
    if args.dry_run:
        return

    trees = [filled[i][0] if i in filled else None for i in range(table.num_rows)]
    levels = [filled[i][1] if i in filled else None for i in range(table.num_rows)]
    table = table.append_column("dst_c2pa_tree", pa.array(trees, type=pa.list_(pa.string())))
    table = table.append_column("c2pa_ai_level", pa.array(levels, type=pa.string()))
    pq.write_table(table, path, compression=compression)
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
