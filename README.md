# reMarkable Bullet Journal Planner

Commercial-grade, OnPlanners-style bullet journal optimized for reMarkable. Includes portrait (full 12/52/365) and landscape (sample) PDFs, plus production/export notes.

## Outputs
- `artifacts/Remarkable_Planner.pdf` — Portrait, full set: 12 monthly spreads (A+B), 52 weekly, 365 daily, with section tabs, anchors, and internal links.
- `artifacts/Remarkable_Planner_Landscape.pdf` — Landscape sample set (single monthly, weekly, daily) with links.
- `artifacts/Planner_Spec.pdf` — Text summary of layouts, link maps, wireframes.
- `artifacts/Production_Export.md` — Production/export checklist.

## Generator
- Script: `scripts/make_planner.py`
- Requirements: Python 3.12+ (tested) and `reportlab`.
  - Install: `py -m pip install reportlab`

## Regenerate PDFs
```bash
py scripts/make_planner.py
```
- Portrait full set is always built.
- Landscape sample set is also built. To make landscape full-count, set `full_counts=True` in the landscape `build` call at the bottom of the script.

## Layout & Interaction
- Canvas: 1404×1872 px (portrait), 1872×1404 px (landscape), warm off-white background, grayscale only.
- Margins: portrait L 120 px, others ~80 px; landscape L 150 px, R ~90 px, others ~80 px.
- Lines: 2–3 px; dot grid 2 px dots, 8–10 px spacing.
- Tabs: text-only, right edge; labels Index, Key, Future, Monthly, Weekly, Daily, Collections, Notes. Tap targets ≥44 px.
- Anchor: small top-right text hotspot pointing to Index.
- Destinations/bookmarks: first page of Index, Key, Future, Monthly (first A page), Weekly (first), Daily (first), Collections (first), Notes.
- Footer codes: Weekly pages show `W#`; Daily pages show `D#`.

## Page Types
- Cover: title, year line, divider.
- Index: two columns with prefilled sections + blank rows.
- Key/Legend: ● Task, ○ Event, — Note, ★ Priority, ✓ Completed, → Migrated, ✕ Canceled.
- Future Log: 12 blocks (3×4) open areas.
- Monthly A: dates 1–31 with open log space.
- Monthly B: tasks page with bullet/checkbox guides.
- Weekly: 4–6 undated blocks, optional habit/focus strip.
- Daily: dot grid, date line, open vertical space.
- Collections: project, reading list, research notes, idea parking lot.
- Notes: full-page dot grid.

## Production / Export (summary)
- PDF print quality; grayscale only; flatten layers; no bleed/crop marks.
- Lossless compression; avoid hairlines; embed/subset Helvetica.
- Keep tabs/anchors off writing areas; verify legibility and tap targets on-device.

## GitHub packaging
- Large generated PDFs (`Remarkable_Planner*.pdf`) are gitignored; regenerate with `py scripts/make_planner.py`.
- Keep `artifacts/Production_Export.md` (relevant checklist) and `artifacts/Planner_Spec.pdf` (spec summary) in the repo.

## Customizing
- Change margins, tabs, anchors, or line weights by editing the constants in `scripts/make_planner.py`.
- Duplicate counts: adjust loops in `build` or toggle landscape `full_counts`.
- To remove footer codes, drop `footer_code` calls in weekly/daily renderers.

