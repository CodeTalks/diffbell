"""Write every copy of Diffbell's mark from one geometry (bell-mark spec).

Stdlib only. Run from the repository root (`make brand` runs it first):

    python3 -I docs/brand/tools/marks.py
    python3 -I docs/brand/tools/marks.py --square   # full-bleed tile SVG to stdout

Writes docs/brand/diffbell-mark.svg, docs/brand/diffbell-tile.svg,
docs/brand/diffbell-lockup.svg, docs/brand/diffbell-lockup-dark.svg,
src/diffbell/web/static/favicon.svg and the `#diffbell` symbol in
src/diffbell/web/static/icons.svg. The wordmark is written by wordmark.py, which
loads these constants from this file. The mark keeps its own two colours in every
theme: amber on the dark theme's bright teal would be 1.08:1.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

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
)  # minus + shorter removed line, cut out as holes
ADDED = (
    "M10.825 16.225a.925.925 0 0 1 1.85 0v.35h.35a.925.925 0 0 1 0 1.85"
    "h-.35v.35a.925.925 0 0 1-1.85 0v-.35h-.35a.925.925 0 0 1 0-1.85h.35z"
    "M16.6 16.55h5.1a.95.95 0 0 1 0 1.9h-5.1a.95.95 0 0 1 0-1.9z"
)  # plus + longer added line
CLAPPER = (
    "M13 25.1h6c.5 0 .86.46.72.94A3.85 3.85 0 0 1 16 29"
    "a3.85 3.85 0 0 1-3.72-2.96c-.14-.48.22-.94.72-.94z"
)
BAND = "M12.7 13.3h6.6a1.9 1.9 0 0 1 0 3.8h-6.6a1.9 1.9 0 0 1 0-3.8z"  # 16 px favicon's one line
SQUIRCLE = (
    "M9.2 0h13.6C28.8 0 32 3.2 32 9.2v13.6C32 28.8 28.8 32 22.8 32"
    "H9.2C3.2 32 0 28.8 0 22.8V9.2C0 3.2 3.2 0 9.2 0z"
)
BODY, ACCENT = BELL + REMOVED, ADDED + CLAPPER
TEAL, AMBER, WHITE = "#0e7c66", "#f59e0b", "#fff"

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">{}</svg>\n'
SYMBOL = re.compile(r'<symbol id="diffbell" viewBox="0 0 32 32">.*?</symbol>')
LOCKUP_MARK = re.compile(r'(<g transform="translate\([^)]+\) scale\([^)]+\)">).*?(</g>)')


def mark(body_fill: str = TEAL, accent_fill: str = AMBER) -> str:
    """The mark's two paths: the bell with the removed diff line cut out, then the accent."""
    return (
        f'<path fill="{body_fill}" fill-rule="evenodd" d="{BODY}"/>'
        f'<path fill="{accent_fill}" d="{ACCENT}"/>'
    )


def tile_svg(*, square: bool = False) -> str:
    """The crafted app tile: deep teal surface with depth, elevated pearl bell, amber diff."""
    defs = (
        "<defs>"
        '<linearGradient id="bg" x1="0.15" y1="0" x2="0.6" y2="1">'
        '<stop offset="0%" stop-color="#159a7e"/>'
        '<stop offset="50%" stop-color="#0e7c66"/>'
        '<stop offset="100%" stop-color="#085949"/>'
        "</linearGradient>"
        '<radialGradient id="glow" cx="50%" cy="14%" r="68%">'
        '<stop offset="0%" stop-color="#4ae3be" stop-opacity="0.22"/>'
        '<stop offset="100%" stop-color="#0e7c66" stop-opacity="0"/>'
        "</radialGradient>"
        '<linearGradient id="bell" x1="0.35" y1="0" x2="0.5" y2="1">'
        '<stop offset="0%" stop-color="#ffffff"/>'
        '<stop offset="72%" stop-color="#f7fbf9"/>'
        '<stop offset="100%" stop-color="#e7f3ef"/>'
        "</linearGradient>"
        '<linearGradient id="amber" x1="0.25" y1="0" x2="0.5" y2="1">'
        '<stop offset="0%" stop-color="#fbb41a"/>'
        '<stop offset="52%" stop-color="#f59e0b"/>'
        '<stop offset="100%" stop-color="#e28705"/>'
        "</linearGradient>"
        '<filter id="shadow" filterUnits="userSpaceOnUse" x="-4" y="-4" width="40" height="40">'
        '<feGaussianBlur in="SourceAlpha" stdDeviation="1.05"/>'
        '<feOffset dy="0.95"/>'
        '<feComponentTransfer><feFuncA type="linear" slope="0.32"/></feComponentTransfer>'
        "</filter>"
    )
    if not square:
        defs += (
            '<linearGradient id="rim" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0%" stop-color="#ffffff" stop-opacity="0.24"/>'
            '<stop offset="35%" stop-color="#ffffff" stop-opacity="0.05"/>'
            '<stop offset="100%" stop-color="#000000" stop-opacity="0.16"/>'
            "</linearGradient>"
            f'<clipPath id="clip"><path d="{SQUIRCLE}"/></clipPath>'
        )
    defs += "</defs>"
    inner = (
        '<rect width="32" height="32" fill="url(#bg)"/>'
        '<rect width="32" height="32" fill="url(#glow)"/>'
        '<g transform="translate(3.52 3.72) scale(0.78)">'
        f'<g filter="url(#shadow)"><path fill="#03261f" d="{BELL}"/>'
        f'<path fill="#03261f" d="{CLAPPER}"/></g>'
        f"{mark('url(#bell)', 'url(#amber)')}"
        "</g>"
    )
    if square:
        return SVG.format(defs + inner)
    rim = f'<path d="{SQUIRCLE}" fill="none" stroke="url(#rim)" stroke-width="0.45"/>'
    return SVG.format(defs + f'<g clip-path="url(#clip)">{inner}{rim}</g>')


def _update_lockup(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    updated, count = LOCKUP_MARK.subn(lambda m: f"{m.group(1)}{mark()}{m.group(2)}", text)
    if count != 1:
        raise SystemExit(f"{path.name}: expected one mark group, found {count}")
    return updated


def outputs(root: Path) -> dict[Path, str]:
    brand = root / "docs" / "brand"
    static = root / "src" / "diffbell" / "web" / "static"
    sprite = (static / "icons.svg").read_text(encoding="utf-8")
    symbol = f'<symbol id="diffbell" viewBox="0 0 32 32">{mark()}</symbol>'
    sprite, count = SYMBOL.subn(lambda _: symbol, sprite)
    if count != 1:
        raise SystemExit(f"icons.svg: expected one #diffbell symbol, found {count}")
    small = f'<path fill="{TEAL}" d="{BELL}"/><path fill="{AMBER}" d="{BAND + CLAPPER}"/>'
    return {
        brand / "diffbell-mark.svg": SVG.format(mark()),
        brand / "diffbell-tile.svg": tile_svg(square=False),
        brand / "diffbell-lockup.svg": _update_lockup(brand / "diffbell-lockup.svg"),
        brand / "diffbell-lockup-dark.svg": _update_lockup(brand / "diffbell-lockup-dark.svg"),
        static / "favicon.svg": SVG.format(small),
        static / "icons.svg": sprite,
    }


def main(root: Path) -> None:
    for file, text in outputs(root).items():
        part = file.with_name(file.name + ".part")
        part.write_text(text, encoding="utf-8")
        os.replace(part, file)  # atomic, like the repo's other generated files


if __name__ == "__main__":
    if sys.argv[1:] == ["--square"]:
        sys.stdout.write(tile_svg(square=True))
    else:
        main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd())
