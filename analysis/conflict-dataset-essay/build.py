"""Draw the essay's plate from the Sudan analysis outputs. Run: python -I build.py"""
import json
import math
import shutil
from pathlib import Path
from xml.sax.saxutils import escape
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # python -I leaves it off the path
import plate_theme  # noqa: E402

HERE = Path(__file__).resolve().parent
SUDAN, OUT = HERE.parent / "sudan-conflict" / "out", HERE / "out"
PUBLIC = HERE.parents[1] / "public" / "work" / "conflict-dataset-essay"

UNIT, PER_ROW, SIZE, GAP = 100, 10, 10, 3
TEXT, TEXT2, RECORD = "#ECEEEC", "#C0C5C4", "#F5B52E"


def rect(x, y, w, fill="none", stroke=None):
    s = f' stroke="{stroke}"' if stroke else ""
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{SIZE}" fill="{fill}"{s}/>'


def text(x, y, s, fill=TEXT2):
    return f'<text x="{x}" y="{y}" fill="{fill}">{escape(s)}</text>'


def main():
    p = json.loads((SUDAN / "precision.json").read_text(encoding="utf-8"))
    total = p["events_since_war_start"]
    rows = [
        ("Place", p["where_prec_4_or_more"], p["where_prec_4_or_more_percent"], "no point or district"),
        ("Date", p["date_prec_3_or_more"], p["date_prec_3_or_more_percent"], "a week or longer"),
    ]
    body = [rect(0, 4, SIZE, RECORD), text(16, 14, f"= {UNIT} events, more precise"),
            rect(250.5, 4.5, SIZE - 1, stroke=TEXT), text(266, 14, "outline = coarse")]
    y = 48
    for label, coarse, share, meaning in rows:
        body += [text(0, y, label, TEXT), text(70, y, f"coarse: {coarse} of {total:,} ({share}%), {meaning}")]
        precise = total - coarse
        for i in range(math.ceil(total / UNIT)):
            x = (i % PER_ROW) * (SIZE + GAP)
            top = y + 10 + (i // PER_ROW) * (SIZE + GAP)
            filled = min(1, max(0, (precise - i * UNIT) / UNIT))
            used = min(1, max(0, (total - i * UNIT) / UNIT))
            if filled:
                body.append(rect(x, top, SIZE * filled, RECORD))
            if used > filled:
                body.append(rect(x + SIZE * filled + 0.5, top + 0.5, max(SIZE * (used - filled) - 1, 0.2), stroke=TEXT).replace(f'height="{SIZE}"', f'height="{SIZE - 1}"'))
        y += 70
    desc = f"Of {total} events, {rows[0][1]} ({rows[0][2]}%) are coarsely placed and {rows[1][1]} ({rows[1][2]}%) are coarsely dated."
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 190" width="520" height="190" role="img" '
        f'font-family="Host Grotesk, system-ui, sans-serif" font-size="13" fill="{TEXT2}">\n'
        f"<title>Sudan events since 15 April 2023, by precision</title>\n<desc>{escape(desc)}</desc>\n" + "\n".join(body) + "\n</svg>\n"
    )
    # The same plate laid out 320 wide for phones, so its text is not scaled down.
    thin = [rect(0, 4, SIZE, RECORD), text(16, 14, f"= {UNIT} events, more precise"),
            rect(0.5, 24.5, SIZE - 1, stroke=TEXT), text(16, 34, "outline = coarse")]
    y = 64
    for label, coarse, share, meaning in rows:
        thin += [text(0, y, label, TEXT), text(0, y + 18, f"coarse: {coarse} of {total:,} ({share}%),"), text(0, y + 36, meaning)]
        precise = total - coarse
        for i in range(math.ceil(total / UNIT)):
            x = (i % PER_ROW) * (SIZE + GAP)
            top = y + 46 + (i // PER_ROW) * (SIZE + GAP)
            filled = min(1, max(0, (precise - i * UNIT) / UNIT))
            used = min(1, max(0, (total - i * UNIT) / UNIT))
            if filled:
                thin.append(rect(x, top, SIZE * filled, RECORD))
            if used > filled:
                thin.append(rect(x + SIZE * filled + 0.5, top + 0.5, max(SIZE * (used - filled) - 1, 0.2), stroke=TEXT).replace(f'height="{SIZE}"', f'height="{SIZE - 1}"'))
        y += 46 + 2 * (SIZE + GAP) + 32
    narrow_svg = svg.replace('viewBox="0 0 520 190" width="520" height="190"', f'viewBox="0 0 320 {y - 30}" width="320" height="{y - 30}"')
    narrow_svg = narrow_svg[:narrow_svg.index("</desc>\n") + 8] + "\n".join(thin) + "\n</svg>\n"
    OUT.mkdir(exist_ok=True)
    (OUT / "plate-1-narrow.svg").write_text(plate_theme.apply(narrow_svg), encoding="utf-8", newline="\n")
    (OUT / "essay.json").write_text(json.dumps({"events_per_square": UNIT}, indent=1) + "\n", encoding="utf-8", newline="\n")
    (OUT / "plate-1.svg").write_text(plate_theme.apply(svg), encoding="utf-8", newline="\n")
    PUBLIC.mkdir(parents=True, exist_ok=True)
    for name in ("plate-1.svg", "plate-1-narrow.svg"):
        shutil.copy2(OUT / name, PUBLIC / name)


if __name__ == "__main__":
    main()
