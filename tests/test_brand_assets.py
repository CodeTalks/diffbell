"""Diffbell's marks come from one geometry (`docs/brand/tools/marks.py`), every copy
carries both paths in the mark's fixed colours, the lockups share one wordmark, and
the PNGs have the sizes the spec names (bell-mark spec)."""

from __future__ import annotations

import importlib.util
import struct
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).parents[1]
BRAND_DIR = ROOT / "docs" / "brand"
TOOLS = BRAND_DIR / "tools"
STATIC = ROOT / "src" / "diffbell" / "web" / "static"
SVG = "{http://www.w3.org/2000/svg}"

# The spec's geometry, pinned here so an edit to marks.py can't move it silently.
BELL = (
    "M16 2.6c1.05 0 1.8.8 1.8 1.8v.45c0 .28.2.52.48.58"
    "C22.25 6.3 24.7 9.65 24.7 14c0 3.55.82 5.8 2.65 7.5"
    "c.75.7.25 2-.8 2H5.45c-1.05 0-1.55-1.3-.8-2"
    "C6.48 19.8 7.3 17.55 7.3 14c0-4.35 2.45-7.7 6.42-8.57"
    "c.28-.06.48-.3.48-.58V4.4c0-1 .75-1.8 1.8-1.8z"
)
REMOVED = (
    "M10.9 10.75h1.7a.95.95 0 0 1 0 1.9h-1.7a.95.95 0 0 1 0-1.9z"
    "M16.6 10.75h3.6a.95.95 0 0 1 0 1.9h-3.6a.95.95 0 0 1 0-1.9z"
)
ADDED = (
    "M10.825 16.225a.925.925 0 0 1 1.85 0v.35h.35a.925.925 0 0 1 0 1.85"
    "h-.35v.35a.925.925 0 0 1-1.85 0v-.35h-.35a.925.925 0 0 1 0-1.85h.35z"
    "M16.6 16.55h5.1a.95.95 0 0 1 0 1.9h-5.1a.95.95 0 0 1 0-1.9z"
)
CLAPPER = (
    "M13 25.1h6c.5 0 .86.46.72.94A3.85 3.85 0 0 1 16 29"
    "a3.85 3.85 0 0 1-3.72-2.96c-.14-.48.22-.94.72-.94z"
)
BAND = "M12.7 13.3h6.6a1.9 1.9 0 0 1 0 3.8h-6.6a1.9 1.9 0 0 1 0-3.8z"
SQUIRCLE = (
    "M9.2 0h13.6C28.8 0 32 3.2 32 9.2v13.6C32 28.8 28.8 32 22.8 32"
    "H9.2C3.2 32 0 28.8 0 22.8V9.2C0 3.2 3.2 0 9.2 0z"
)
BODY, ACCENT = BELL + REMOVED, ADDED + CLAPPER
TEAL, AMBER, WHITE = "#0e7c66", "#f59e0b", "#fff"
SHIELD = "M16 2 4 6.2v8.6C4 22 9 27.6 16 30c7-2.4 12-8 12-15.2V6.2z"  # the old mark
LOCKUPS = ["diffbell-lockup.svg", "diffbell-lockup-dark.svg"]
TEXT_SUFFIXES = {".svg", ".py", ".md", ".html", ".css", ".js", ".json", ".txt"}

Painted = tuple[str | None, str | None, str | None]  # (d, fill, fill-rule)


def load_marks() -> ModuleType:
    spec = importlib.util.spec_from_file_location("diffbell_brand_marks", TOOLS / "marks.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def path_elements(file: Path) -> list[ET.Element]:
    return list(ET.parse(file).getroot().iter(f"{SVG}path"))


def path_data(file: Path) -> list[str | None]:
    return [p.get("d") for p in path_elements(file)]


def painted(elements: list[ET.Element]) -> list[Painted]:
    return [(p.get("d"), p.get("fill"), p.get("fill-rule")) for p in elements]


def wordmark() -> str:
    [d] = path_data(BRAND_DIR / "diffbell-wordmark.svg")
    assert d
    return d


def sprite_symbol(symbol: str) -> list[ET.Element]:
    root = ET.parse(STATIC / "icons.svg").getroot()
    [element] = [s for s in root.iter(f"{SVG}symbol") if s.get("id") == symbol]
    return list(element.iter(f"{SVG}path"))


def test_marks_py_holds_the_spec_geometry() -> None:
    marks = load_marks()
    assert (marks.BELL, marks.REMOVED, marks.ADDED, marks.CLAPPER, marks.BAND, marks.SQUIRCLE) == (
        BELL,
        REMOVED,
        ADDED,
        CLAPPER,
        BAND,
        SQUIRCLE,
    )
    assert (marks.TEAL, marks.AMBER, marks.WHITE) == (TEAL, AMBER, WHITE)


def test_every_generated_copy_is_up_to_date() -> None:
    for file, text in load_marks().outputs(ROOT).items():
        assert file.read_text(encoding="utf-8") == text, f"{file.relative_to(ROOT)}: run make brand"


@pytest.mark.parametrize(
    ("name", "body", "accent"),
    [
        ("diffbell-mark.svg", TEAL, AMBER),
        ("diffbell-tile.svg", "url(#bell)", "url(#amber)"),
        *((n, TEAL, AMBER) for n in LOCKUPS),
    ],
)
def test_every_mark_carries_both_paths_in_its_fixed_colours(
    name: str, body: str, accent: str
) -> None:
    marks = [p for p in painted(path_elements(BRAND_DIR / name)) if p[0] in (BODY, ACCENT)]
    assert marks == [(BODY, body, "evenodd"), (ACCENT, accent, None)]


def test_the_square_tile_shares_the_mark_without_a_squircle_clip() -> None:
    root = ET.fromstring(load_marks().tile_svg(square=True))
    paths = list(root.iter(f"{SVG}path"))
    marks = [p for p in painted(paths) if p[0] in (BODY, ACCENT)]
    assert marks == [(BODY, "url(#bell)", "evenodd"), (ACCENT, "url(#amber)", None)]
    assert list(root.iter(f"{SVG}clipPath")) == []


def test_the_sprite_mark_has_fixed_fills() -> None:
    # The header's CSS no longer colours the mark: a currentColor body would turn
    # grey in light mode and near-white in dark (--text).
    assert painted(sprite_symbol("diffbell")) == [(BODY, TEAL, "evenodd"), (ACCENT, AMBER, None)]
    assert [p.get("d") for p in sprite_symbol("diffbell-wordmark")] == [wordmark()]


def test_the_favicon_is_the_small_mark() -> None:
    assert painted(path_elements(STATIC / "favicon.svg")) == [
        (BELL, TEAL, None),
        (BAND + CLAPPER, AMBER, None),
    ]
    assert "<style" not in (STATIC / "favicon.svg").read_text(encoding="utf-8")


def test_no_brand_file_keeps_the_shield() -> None:
    # Scoped: the ADRs and the rename specs and plans keep the shield as history.
    files = [*BRAND_DIR.rglob("*"), *STATIC.rglob("*")]
    stale = [
        str(f.relative_to(ROOT))
        for f in files
        if f.is_file() and f.suffix in TEXT_SUFFIXES and SHIELD in f.read_text(encoding="utf-8")
    ]
    assert stale == []


def test_wordmark_py_takes_the_mark_from_marks_py() -> None:
    source = (TOOLS / "wordmark.py").read_text(encoding="utf-8")
    assert 'with_name("marks.py")' in source
    assert BELL[:20] not in source and SHIELD not in source


@pytest.mark.parametrize("name", LOCKUPS)
def test_the_lockups_use_the_wordmark(name: str) -> None:
    assert wordmark() in path_data(BRAND_DIR / name)


def test_the_wordmark_follows_the_text_colour() -> None:
    [element] = path_elements(BRAND_DIR / "diffbell-wordmark.svg")
    assert element.get("fill") == "currentColor"


def png_size(file: Path) -> tuple[int, int]:
    head = file.read_bytes()[:24]
    assert head[:8] == b"\x89PNG\r\n\x1a\n", file
    width, height = struct.unpack(">II", head[16:24])
    return width, height


@pytest.mark.parametrize(
    ("file", "size"),
    [
        (BRAND_DIR / "diffbell-avatar-512.png", 512),
        (BRAND_DIR / "diffbell-icon-1024.png", 1024),
        (STATIC / "apple-touch-icon.png", 180),
    ],
)
def test_the_pngs_have_their_sizes(file: Path, size: int) -> None:
    assert png_size(file) == (size, size)


def test_the_font_license_is_kept() -> None:
    text = (BRAND_DIR / "Figtree-OFL.txt").read_text(encoding="utf-8")
    assert "Figtree" in text and "SIL Open Font License" in text


def corner_alpha(file: Path) -> int:
    """Alpha of the top-left pixel of an 8-bit PNG, read with the stdlib.

    rsvg-convert writes colour type 2 (RGB, no alpha channel: opaque) when `-b` gives a
    background and type 6 (RGBA) otherwise."""
    data = file.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", file
    pos, idat, colour = 8, b"", 0
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos : pos + 4])
        kind, body = data[pos + 4 : pos + 8], data[pos + 8 : pos + 8 + length]
        if kind == b"IHDR":
            assert body[8] == 8 and body[9] in (2, 6), "expected 8-bit RGB or RGBA"
            colour = body[9]
        elif kind == b"IDAT":
            idat += body
        pos += 12 + length
    # Byte 0 of row 0 is the filter type, bytes 1..4 the first pixel's RGBA. In the
    # first row's first pixel every PNG filter leaves the raw value unchanged (no left
    # or upper neighbour), so the decoded alpha is the byte at index 4.
    return zlib.decompress(idat)[4] if colour == 6 else 255


@pytest.mark.parametrize(
    ("file", "alpha"),
    [
        (BRAND_DIR / "diffbell-avatar-512.png", 255),
        (STATIC / "apple-touch-icon.png", 255),
        (BRAND_DIR / "diffbell-icon-1024.png", 0),
    ],
)
def test_the_corners_are_full_bleed_or_transparent(file: Path, alpha: int) -> None:
    assert corner_alpha(file) == alpha
