"""Generate a simple PDF handoff summary for the reMarkable bullet journal."""

from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import portrait
from reportlab.pdfgen import canvas


PAGESIZE = (1404, 1872)
OUTPUT = Path("artifacts/Planner_Spec.pdf")


def generate():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUTPUT), pagesize=portrait(PAGESIZE))

    margin_left = 120
    margin_top = 180
    line_height = 20

    sections = [
        (
            "Cover",
            [
                "Title: Digital Bullet Journal",
                "Subtitle: Year (blank)",
                "Divider under subtitle",
                "Tabs and anchor consistent",
            ],
        ),
        (
            "Master Index",
            [
                "Two columns: Section | Page #",
                "Prefill: Future Log, Monthly Log, Weekly Log, Daily Log, Goals, Collections, Notes",
                "Leave blank rows",
                "Tabs + anchor",
            ],
        ),
        (
            "Key / Legend",
            [
                "● Task, ○ Event, — Note, ★ Priority, ✓ Completed, → Migrated, ✕ Canceled",
                "Generous spacing",
                "Tabs + anchor",
            ],
        ),
        (
            "Future Log",
            [
                "12 month blocks (3x4)",
                "Month label + open area",
                "No grids inside",
                "Tabs + anchor",
            ],
        ),
        (
            "Monthly Log A",
            [
                "Left column 1–31",
                "Right open logging space",
                "No weekdays",
                "Tabs + anchor",
            ],
        ),
        (
            "Monthly Log B (Tasks)",
            [
                "Title: Monthly Tasks",
                "Open task area",
                "Optional light bullet/checkbox guides",
                "Tabs + anchor",
            ],
        ),
        (
            "Weekly Log",
            [
                "4–6 undated blocks",
                "Optional habit dots, focus, reflection",
                "No day names",
                "Tabs + anchor",
            ],
        ),
        (
            "Daily Log",
            [
                "Dot grid background",
                "Header line for date",
                "Open vertical space; no hours",
                "Tabs + anchor",
            ],
        ),
        (
            "Collections",
            [
                "Project planning: title + open dotted/ruled body",
                "Reading list: Title/Author/Status light columns",
                "Research notes: title + dotted body",
                "Idea parking lot: dotted body + narrow bullet margin",
                "Tabs + anchor",
            ],
        ),
        (
            "Notes",
            [
                "Full-page dot grid",
                "Optional small title line",
                "Tabs + anchor",
            ],
        ),
        (
            "Production / Export",
            [
                "PDF print quality 1404x1872 (portrait), 1872x1404 (landscape)",
                "Grayscale; warm off-white; strokes 2–3 px; dot grid 2 px/8–10 px",
                "Margins: portrait L120/others ~80; landscape L140–160/others ~80–100",
                "Tabs right edge; anchor top-right; \u226544 px tap targets",
                "Flatten layers; no bleed/crop marks; lossless compression",
                "Helvetica embedded; dark charcoal text; avoid light grays",
                "Check: tabs clear of writing; stroke survives; undated fields; on-device legibility",
            ],
        ),
        (
            "Link Map (Portrait)",
            [
                "Tabs x\u22481320; y: 180, 320, 460, 600, 740, 880, 1020, 1160",
                "Labels: Index, Key, Future, Monthly, Weekly, Daily, Collections, Notes",
                "Anchor hotspot: x\u22481220, y\u224872, size ~60x28 px",
                "Tap targets \u226544x44 px; keep clear of writing area",
            ],
        ),
        (
            "Link Map (Landscape)",
            [
                "Tabs x\u22481785; y: 140, 260, 380, 500, 620, 740, 860, 980",
                "Labels: Index, Key, Future, Monthly, Weekly, Daily, Collections, Notes",
                "Anchor hotspot: x\u22481680, y\u224860, size ~60x28 px",
                "Tap targets \u226544x44 px; keep clear of writing area",
            ],
        ),
    ]

    for title, bullets in sections:
        c.setFont("Helvetica-Bold", 22)
        c.drawString(margin_left, PAGESIZE[1] - margin_top, title)
        c.setFont("Helvetica", 13)
        y = PAGESIZE[1] - margin_top - 30
        for bullet in bullets:
            c.drawString(margin_left + 10, y, f"- {bullet}")
            y -= line_height
        c.showPage()

    draw_wireframes(c)

    c.save()
    print(f"Wrote {OUTPUT}")


def draw_wireframes(c: canvas.Canvas):
    """Add simple wireframe sketches for key layouts."""
    c.setFont("Helvetica-Bold", 20)
    c.drawString(70, PAGESIZE[1] - 120, "Wireframe — Weekly (Undated)")
    c.setStrokeColor(colors.black)
    c.setLineWidth(2)
    top = PAGESIZE[1] - 180
    left = 70
    width = 600
    height = 220
    # Two rows of three blocks
    for row in range(2):
        for col in range(3):
            x = left + col * (width / 3 + 20)
            y = top - row * (height + 20)
            c.rect(x, y - height, width / 3, height)
    c.setFont("Helvetica", 12)
    c.drawString(left, top - 2 * (height + 20) - 10, "Optional: habit strip / focus / reflection")
    c.showPage()

    c.setFont("Helvetica-Bold", 20)
    c.drawString(70, PAGESIZE[1] - 120, "Wireframe — Daily")
    c.setLineWidth(2)
    # Header line
    c.line(70, PAGESIZE[1] - 160, 500, PAGESIZE[1] - 160)
    c.setFont("Helvetica", 12)
    c.drawString(70, PAGESIZE[1] - 180, "Date line")
    # Dot grid hint box
    c.rect(70, 200, PAGESIZE[0] - 140, PAGESIZE[1] - 380)
    c.drawString(80, 190, "Open dotted body (no hours)")
    c.showPage()


if __name__ == "__main__":
    generate()

