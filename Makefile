.PHONY: check lint type test fmt brand guide

check: lint type test

lint:
	uv run ruff check .
	uv run ruff format --check .

type:
	uv run mypy src tests scripts

test:
	uv run pytest -q

fmt:
	uv run ruff format .
	uv run ruff check --fix .

# Rebuild the brand assets (manual; needs `brew install librsvg`). marks.py writes every
# SVG copy of the mark (including the lockups' mark group) first; regenerating the
# wordmark outlines needs the font (docs/brand/tools/wordmark.py).
# The avatar and the touch icon render the full-bleed square tile (`--square`): Telegram
# crops to a circle and iOS applies its own rounded mask, so their gradients run edge to edge.
brand:
	@command -v rsvg-convert >/dev/null || { echo "make brand needs rsvg-convert: brew install librsvg" >&2; exit 1; }
	python3 -I docs/brand/tools/marks.py
	python3 -I docs/brand/tools/marks.py --square | rsvg-convert -w 512 -h 512 -o docs/brand/diffbell-avatar-512.png
	rsvg-convert -w 1024 -h 1024 docs/brand/diffbell-tile.svg -o docs/brand/diffbell-icon-1024.png
	python3 -I docs/brand/tools/marks.py --square | rsvg-convert -w 180 -h 180 -o src/diffbell/web/static/apple-touch-icon.png

# Regenerate docs/telegram-setup.md from the guide's single source,
# src/diffbell/web/static/guide.json (tests/test_guide_doc.py fails while they differ).
guide:
	uv run python scripts/gen_guide.py
