# Renovation PDF: source files

Everything needed to change and rebuild the renovation PDFs.

- `main-room-renovation.pdf` (Bulgarian, 12 pages) and `main-room-renovation-EN.pdf` (English, 11 pages) are built from these files.
- Each page is one HTML file: `name.html` (English) and `name-bg.html` (Bulgarian). Change both, except `options-bg.html` (Bulgarian only).
- Page order: board, room3d, plan-final, kitchen, electrical, walls, shopping, bath-board, bath3d, bath-plan, bath-shopping, options.
- The 3D pages (`room3d`, `bath3d`) are three.js scenes (`three.min.js`); `common.js` / `common-bg.js` hold the shared plan drawing code; `photos/` holds the product pictures.

## Rebuild

Needs Google Chrome, Git Bash and Python with `pypdf` and `pymupdf`.

```
./build.sh          # prints every page to pdf/ and merges both PDFs
./pr.sh walls 1800  # reprint one page (name, page height in px), then: python merge.py
```

After changing `room3d.html` or `bath3d.html`, also run `python make_viewer.py` to update the walk-around viewers in `../3d-view/`.
After changing `alternatives.json`, run it too. Each option there has `style`, `tier`, optional `finish` and `shape` (how the 3D form changes), and `tex` (a texture photo); presets are computed from style and tier in `make_viewer.py`. Viewer-only items (wall paint, TV wall, kitchen wall storage) are in `VIRTUAL` there.

If a page prints as 2 pages, its content got taller: raise its height in `build.sh`.

## Notes

- Totals are written in several places: the shopping pages (the summary cards at the top are typed in by hand, the table is computed), the boards (`board`, `bath-board`) and the cross-references (the bathroom shopping page uses the main room total).
- Bulgarian text often uses non-breaking spaces (e.g. "12 W"), so exact-text search can miss.
