# Watan Enterprise – Freezer Stock Sale ad (1080 × 1080)

**Final PNG:** `export/watan-freezer-stock-sale-1080.png` (exactly 1080×1080). A sharper 2160×2160 copy is at `export/…@2x.png`.

## Editing
- `ad.html` is the whole design: text, colours (CSS variables at the top), sizes and positions.
  Open it in a browser to preview.
- To re-export, run `node tools/render.js` (1080 px) or `node tools/render.js 2` (2160 px). This needs Playwright and Chromium.
- Fonts: Inter Display / Inter. If they are missing, a similar sans-serif font is used instead.

## Asset pipeline
1. `assets/original/` holds the supplied photos and the logo, unchanged.
2. `python3 tools/remove_brand_marks.py` writes `assets/clean/`. It removes third-party logos and stickers by filling them in from the surrounding cabinet surface.
3. `python3 tools/cutout.py` writes `assets/cutouts/`, the transparent product cutouts. It needs `opencv-python-headless` and `scipy`.
