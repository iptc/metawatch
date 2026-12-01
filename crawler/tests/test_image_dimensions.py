"""Image dimensions come from the pixel data, not stale metadata tags."""

from pmd_crawler.images import _extract_dimensions


def test_composite_size_beats_stale_ifd0():
    # dca-gt, 2026-11: a 625 px Photoshop "Save a Copy" of a 1024 px master.
    tags = {
        "File:ImageWidth": 625,
        "File:ImageHeight": 625,
        "IFD0:ImageWidth": 1024,
        "IFD0:ImageHeight": 1024,
        "ExifIFD:ExifImageWidth": 625,
        "ExifIFD:ExifImageHeight": 625,
        "Composite:ImageSize": "625 625",
    }
    assert _extract_dimensions(tags) == (625, 625)


def test_composite_size_without_n_flag_format():
    assert _extract_dimensions({"Composite:ImageSize": "800x600"}) == (800, 600)


def test_falls_back_to_width_height_tags():
    assert _extract_dimensions({"PNG:ImageWidth": 320, "PNG:ImageHeight": 200}) == (320, 200)


def test_no_dimensions():
    assert _extract_dimensions({"XMP-dc:Title": "x"}) is None
