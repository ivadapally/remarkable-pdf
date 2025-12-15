"""Generate reMarkable-ready bullet journal planner PDFs (portrait + landscape)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from reportlab.lib import colors
from reportlab.lib.pagesizes import portrait
from reportlab.pdfgen import canvas

# Drawing constants
DOT_DIAMETER = 2
DOT_SPACING = 9  # between 8–10 px from spec
LINE_WIDTH = 2.5

TABS = ["Index", "Key", "Future", "Monthly", "Weekly", "Daily", "Collections", "Notes"]
TABS_Y_PORTRAIT = [180, 320, 460, 600, 740, 880, 1020, 1160]
TABS_Y_LANDSCAPE = [140, 260, 380, 500, 620, 740, 860, 980]
DESTS = {
    "Index": "dest_index",
    "Key": "dest_key",
    "Future": "dest_future",
    "Monthly": "dest_monthly",
    "Weekly": "dest_weekly",
    "Daily": "dest_daily",
    "Collections": "dest_collections",
    "Notes": "dest_notes",
}


@dataclass
class Layout:
    name: str
    width: int
    height: int
    margin_left: int
    margin_right: int
    margin_top: int
    margin_bottom: int
    tabs_y: list[int]
    tab_x: int
    anchor_x: int
    anchor_y: int
    output: Path

    @property
    def pagesize(self) -> tuple[int, int]:
        return (self.width, self.height)


PORTRAIT = Layout(
    name="portrait",
    width=1404,
    height=1872,
    margin_left=120,
    margin_right=80,
    margin_top=80,
    margin_bottom=80,
    tabs_y=TABS_Y_PORTRAIT,
    tab_x=1320,
    anchor_x=1220,
    anchor_y=30,
    output=Path("artifacts/Remarkable_Planner.pdf"),
)

LANDSCAPE = Layout(
    name="landscape",
    width=1872,
    height=1404,
    margin_left=150,
    margin_right=90,
    margin_top=80,
    margin_bottom=80,
    tabs_y=TABS_Y_LANDSCAPE,
    tab_x=1785,
    anchor_x=1680,
    anchor_y=30,
    output=Path("artifacts/Remarkable_Planner_Landscape.pdf"),
)


def new_canvas(layout: Layout) -> canvas.Canvas:
    layout.output.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(layout.output), pagesize=portrait(layout.pagesize))
    c.setStrokeColor(colors.black)
    c.setFillColor(colors.black)
    c.setLineWidth(LINE_WIDTH)
    return c


def warm_background(c: canvas.Canvas, layout: Layout):
    c.saveState()
    warm = colors.Color(0.965, 0.96, 0.94)  # warm off-white
    c.setFillColor(warm)
    c.setStrokeColor(warm)
    c.rect(0, 0, layout.width, layout.height, fill=1, stroke=0)
    c.restoreState()


def draw_dot_grid(
    c: canvas.Canvas,
    layout: Layout,
    left: int | None = None,
    bottom: int | None = None,
    right: int | None = None,
    top: int | None = None,
):
    """Fill a region with a light dot grid."""
    left = left if left is not None else layout.margin_left
    bottom = bottom if bottom is not None else layout.margin_bottom
    right = right if right is not None else layout.width - layout.margin_right
    top = top if top is not None else layout.height - layout.margin_top

    c.saveState()
    c.setFillColor(colors.Color(0.3, 0.3, 0.3))
    x = left
    while x <= right:
        y = bottom
        while y <= top:
            c.circle(x, y, DOT_DIAMETER / 2.0, stroke=0, fill=1)
            y += DOT_SPACING
        x += DOT_SPACING
    c.restoreState()


def header_text(c: canvas.Canvas, layout: Layout, text: str):
    c.setFont("Helvetica-Bold", 22)
    c.drawString(layout.margin_left, layout.height - layout.margin_top - 10, text)


def add_tabs_and_anchor(
    c: canvas.Canvas,
    layout: Layout,
    labels: Iterable[str],
    y_positions: Iterable[int],
    dest_map: dict[str, str],
    anchor_text: str = "Index →",
):
    """Place text-only tabs along the right edge and a small anchor top-right."""
    tab_x = layout.tab_x
    c.setFont("Helvetica", 12)
    for label, y in zip(labels, y_positions):
        c.drawString(tab_x, y, label)
        dest = dest_map.get(label)
        if dest:
            c.linkRect(
                "",
                dest,
                (tab_x - 6, y - 4, tab_x + 70, y + 16),
                relative=0,
                thickness=0,
            )
    # Anchor
    c.setFont("Helvetica", 10)
    c.drawRightString(layout.anchor_x, layout.height - layout.anchor_y, anchor_text)
    anchor_dest = dest_map.get("Index")
    if anchor_dest:
        c.linkRect(
            "",
            anchor_dest,
            (
                layout.anchor_x - 70,
                layout.height - layout.anchor_y - 6,
                layout.anchor_x,
                layout.height - layout.anchor_y + 14,
            ),
            relative=0,
            thickness=0,
        )


def footer_code(c: canvas.Canvas, layout: Layout, code: str):
    c.setFont("Helvetica", 10)
    c.drawRightString(layout.width - layout.margin_right, layout.margin_bottom / 2, code)


def cover_page(c: canvas.Canvas, layout: Layout):
    warm_background(c, layout)
    header_text(c, layout, "Digital Bullet Journal")
    c.setFont("Helvetica", 14)
    c.drawString(layout.margin_left, layout.height - layout.margin_top - 40, "Year: __________")
    c.line(
        layout.margin_left,
        layout.height - layout.margin_top - 50,
        layout.width - layout.margin_right,
        layout.height - layout.margin_top - 50,
    )
    add_tabs_and_anchor(c, layout, TABS, layout.tabs_y, DESTS)
    c.showPage()


def index_page(c: canvas.Canvas, layout: Layout):
    c.bookmarkPage(DESTS["Index"])
    warm_background(c, layout)
    header_text(c, layout, "Index")
    add_tabs_and_anchor(c, layout, TABS, layout.tabs_y, DESTS)
    c.setFont("Helvetica", 12)
    col_left = layout.margin_left
    col_right = layout.width - layout.margin_right - 200
    top = layout.height - layout.margin_top - 80
    row_h = 22
    prefilled = ["Future Log", "Monthly Log", "Weekly Log", "Daily Log", "Goals", "Collections", "Notes"]
    c.setFont("Helvetica-Bold", 12)
    c.drawString(col_left, top, "Section")
    c.drawString(col_right, top, "Page #")
    y = top - row_h
    c.setFont("Helvetica", 12)
    for entry in prefilled + [""] * 10:
        c.drawString(col_left, y, entry)
        c.line(col_right - 10, y - 3, col_right + 60, y - 3)
        y -= row_h
    c.showPage()


def key_page(c: canvas.Canvas, layout: Layout):
    c.bookmarkPage(DESTS["Key"])
    warm_background(c, layout)
    header_text(c, layout, "Key / Legend")
    add_tabs_and_anchor(c, layout, TABS, layout.tabs_y, DESTS)
    entries = [
        "● Task",
        "○ Event",
        "— Note",
        "★ Priority",
        "✓ Completed",
        "→ Migrated",
        "✕ Canceled",
    ]
    y = layout.height - layout.margin_top - 80
    c.setFont("Helvetica", 14)
    for entry in entries:
        c.drawString(layout.margin_left, y, entry)
        y -= 28
    c.showPage()


def future_log_page(c: canvas.Canvas, layout: Layout):
    c.bookmarkPage(DESTS["Future"])
    warm_background(c, layout)
    header_text(c, layout, "Future Log (12 months)")
    add_tabs_and_anchor(c, layout, TABS, layout.tabs_y, DESTS)
    cols = 3
    rows = 4
    padding = 20
    grid_left = layout.margin_left
    grid_right = layout.width - layout.margin_right
    grid_top = layout.height - layout.margin_top - 100
    grid_bottom = layout.margin_bottom
    cell_w = (grid_right - grid_left - padding * (cols - 1)) / cols
    cell_h = (grid_top - grid_bottom - padding * (rows - 1)) / rows
    c.setFont("Helvetica-Bold", 12)
    month_placeholders = ["Month"] * 12
    idx = 0
    for r in range(rows):
        for col in range(cols):
            x = grid_left + col * (cell_w + padding)
            y = grid_top - r * (cell_h + padding)
            c.rect(x, y - cell_h, cell_w, cell_h, stroke=1, fill=0)
            c.drawString(x + 8, y - 18, month_placeholders[idx])
            idx += 1
    c.showPage()


def monthly_log_page(c: canvas.Canvas, layout: Layout, label: str = "Monthly Log (Page A)", index: int = 1):
    if index == 1:
        c.bookmarkPage(DESTS["Monthly"])
    warm_background(c, layout)
    header_text(c, layout, label)
    add_tabs_and_anchor(c, layout, TABS, layout.tabs_y, DESTS)
    c.setFont("Helvetica", 12)
    left_col_x = layout.margin_left
    y = layout.height - layout.margin_top - 80
    for day in range(1, 32):
        c.drawString(left_col_x, y, f"{day}")
        c.line(left_col_x + 30, y - 2, layout.width - layout.margin_right, y - 2)
        y -= 24
    c.showPage()


def monthly_tasks_page(c: canvas.Canvas, layout: Layout, label: str = "Monthly Tasks (Page B)", index: int = 1):
    warm_background(c, layout)
    header_text(c, layout, label)
    add_tabs_and_anchor(c, layout, TABS, layout.tabs_y, DESTS)
    c.setFont("Helvetica", 12)
    y = layout.height - layout.margin_top - 80
    for _ in range(28):
        c.circle(layout.margin_left + 4, y + 3, 3, stroke=1, fill=0)
        c.line(layout.margin_left + 16, y, layout.width - layout.margin_right, y)
        y -= 26
    c.showPage()


def weekly_page(c: canvas.Canvas, layout: Layout, index: int):
    if index == 1:
        c.bookmarkPage(DESTS["Weekly"])
    warm_background(c, layout)
    header_text(c, layout, "Weekly (Undated)")
    add_tabs_and_anchor(c, layout, TABS, layout.tabs_y, DESTS)
    cols = 3
    rows = 2
    padding = 16
    grid_left = layout.margin_left
    grid_right = layout.width - layout.margin_right
    grid_top = layout.height - layout.margin_top - 100
    grid_bottom = layout.margin_bottom + 140
    cell_w = (grid_right - grid_left - padding * (cols - 1)) / cols
    cell_h = (grid_top - grid_bottom - padding * (rows - 1)) / rows
    c.setFont("Helvetica", 11)
    for r in range(rows):
        for col in range(cols):
            x = grid_left + col * (cell_w + padding)
            y = grid_top - r * (cell_h + padding)
            c.rect(x, y - cell_h, cell_w, cell_h, stroke=1, fill=0)
            c.drawString(x + 6, y - 16, "Week block")
    # Optional habit/focus strip
    c.setFont("Helvetica", 11)
    c.drawString(layout.margin_left, layout.margin_bottom + 110, "Habit dots / Weekly focus / Reflection")
    c.line(layout.margin_left, layout.margin_bottom + 100, grid_right, layout.margin_bottom + 100)
    footer_code(c, layout, f"W{index}")
    c.showPage()


def daily_page(c: canvas.Canvas, layout: Layout, index: int):
    if index == 1:
        c.bookmarkPage(DESTS["Daily"])
    warm_background(c, layout)
    header_text(c, layout, "Daily")
    add_tabs_and_anchor(c, layout, TABS, layout.tabs_y, DESTS)
    # Date line
    c.line(
        layout.margin_left,
        layout.height - layout.margin_top - 40,
        layout.margin_left + 300,
        layout.height - layout.margin_top - 40,
    )
    c.setFont("Helvetica", 11)
    c.drawString(layout.margin_left, layout.height - layout.margin_top - 55, "Date")
    draw_dot_grid(c, layout)
    footer_code(c, layout, f"D{index}")
    c.showPage()


def collections_pages(c: canvas.Canvas, layout: Layout):
    # Project planning
    c.bookmarkPage(DESTS["Collections"])
    warm_background(c, layout)
    header_text(c, layout, "Collection — Project")
    add_tabs_and_anchor(c, layout, TABS, layout.tabs_y, DESTS)
    draw_dot_grid(c, layout)
    c.showPage()

    # Reading list
    warm_background(c, layout)
    header_text(c, layout, "Collection — Reading List")
    add_tabs_and_anchor(c, layout, TABS, layout.tabs_y, DESTS)
    c.setFont("Helvetica-Bold", 12)
    headers = ["Title", "Author", "Status"]
    col_x = [layout.margin_left, layout.margin_left + 260, layout.margin_left + 520]
    y = layout.height - layout.margin_top - 80
    for hx, text in zip(col_x, headers):
        c.drawString(hx, y, text)
    c.setFont("Helvetica", 12)
    row_y = y - 24
    for _ in range(14):
        c.line(layout.margin_left, row_y, layout.width - layout.margin_right, row_y)
        row_y -= 26
    c.showPage()

    # Research notes
    warm_background(c, layout)
    header_text(c, layout, "Collection — Research Notes")
    add_tabs_and_anchor(c, layout, TABS, layout.tabs_y, DESTS)
    draw_dot_grid(c, layout)
    c.showPage()

    # Idea parking lot
    warm_background(c, layout)
    header_text(c, layout, "Collection — Idea Parking Lot")
    add_tabs_and_anchor(c, layout, TABS, layout.tabs_y, DESTS)
    c.setLineWidth(LINE_WIDTH)
    c.setFont("Helvetica", 12)
    y = layout.height - layout.margin_top - 80
    for _ in range(28):
        c.circle(layout.margin_left + 6, y + 3, 3, stroke=1, fill=0)
        c.line(layout.margin_left + 18, y, layout.width - layout.margin_right, y)
        y -= 26
    c.showPage()


def notes_page(c: canvas.Canvas, layout: Layout):
    c.bookmarkPage(DESTS["Notes"])
    warm_background(c, layout)
    header_text(c, layout, "Notes")
    add_tabs_and_anchor(c, layout, TABS, layout.tabs_y, DESTS)
    draw_dot_grid(c, layout)
    c.showPage()


def build(layout: Layout, full_counts: bool = True):
    c = new_canvas(layout)
    cover_page(c, layout)
    index_page(c, layout)
    key_page(c, layout)
    future_log_page(c, layout)
    if full_counts:
        for i in range(1, 13):
            monthly_log_page(c, layout, f"Monthly Log (Page A) — {i}", i)
            monthly_tasks_page(c, layout, f"Monthly Tasks (Page B) — {i}", i)
        for i in range(1, 53):
            weekly_page(c, layout, i)
        for i in range(1, 366):
            daily_page(c, layout, i)
    else:
        monthly_log_page(c, layout)
        monthly_tasks_page(c, layout)
        weekly_page(c, layout, 1)
        daily_page(c, layout, 1)
    collections_pages(c, layout)
    notes_page(c, layout)
    c.save()
    print(f"Wrote {layout.output}")


if __name__ == "__main__":
    # Portrait: full set (12/52/365)
    build(PORTRAIT, full_counts=True)
    # Landscape: sample set (single instances to keep size reasonable). Flip to True if full duplication is desired.
    build(LANDSCAPE, full_counts=False)

