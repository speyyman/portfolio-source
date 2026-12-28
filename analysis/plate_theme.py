"""Make a chart written with the dark colours follow the reader's light or dark setting.

apply() swaps each known colour for a CSS variable, then adds both palettes and a background to the SVG.
Readers whose browser ignores the setting inside images (older Safari) get the complete dark chart."""
import base64
import re
from pathlib import Path

# name: (dark, light). The dark values are the ones the build scripts write.
PALETTE = {
    "bg": ("#17191a", "#EBEDED"), "ink": ("#ECEEEC", "#0f1112"), "ink2": ("#C0C5C4", "#3E4446"),
    "rule": ("#2F3334", "#CDD2D2"), "rs": ("#4E5354", "#969D9D"), "band": ("#232627", "#DEE2E2"),
    "rec": ("#F5B52E", "#F2A900"), "met": ("#7FB2E5", "#2A5F95"), "img": ("#F07C90", "#B0243F"),
    "neu": ("#7F8789", "#6B7375"),
}
NAMES = {dark: name for name, (dark, _) in PALETTE.items()} | {"#1A1A19": "bg"}

# A chart shown as an image cannot use the page's font, so each one carries the letters it needs (a subset of Host Grotesk, OFL).
FONT = ("@font-face{font-family:'Host Grotesk';font-weight:300 800;src:url(data:font/woff2;base64,"
        + base64.b64encode(Path(__file__).with_name("chart-font.woff2").read_bytes()).decode() + ")}")
# On the light panel saffron alone is faint: shapes get a thin dark edge, and lines a deeper tone.
_shapes = ",".join(f'{t}[style*="fill:{g}var(--rec)"]' for t in ("rect", "circle", "path") for g in ("", " "))
_lines = ",".join(f'[style*="stroke:{g}var(--rec)"]' for g in ("", " "))
EDGES = f"{_shapes}{{stroke:#4a3300;stroke-width:.7}}{_lines}{{stroke:#a87400!important}}"


def style_block():
    dark = "".join(f"--{n}:{d};" for n, (d, _) in PALETTE.items())
    light = "".join(f"--{n}:{v};" for n, (_, v) in PALETTE.items())
    return (f"<style>{FONT}:root{{{dark}}}@media (prefers-color-scheme:light){{:root{{{light}}}{EDGES}}}</style>")


def _retag(match):
    tag, attrs, end = match.groups()
    styles = []

    def take(m):
        name = NAMES.get(m.group(2).upper())
        if not name:
            return m.group(0)
        styles.append(f"{m.group(1)}:var(--{name})")
        return ""

    attrs = re.sub(r'\s(fill|stroke)="(#[0-9A-Fa-f]{6})"', take, attrs)
    if styles:
        attrs += f' style="{";".join(styles)}"'
    return f"<{tag}{attrs}{end}>"


def apply(svg):
    if "--bg:" in svg:
        return svg
    svg = re.sub(r"<(svg|g|rect|circle|line|path|text|polyline|polygon)\b([^<>]*?)(/?)>", _retag, svg)
    # Charts drawn by matplotlib carry their colours inside style attributes.
    svg = re.sub(r'style="[^"]*"', lambda m: re.sub(
        r"#[0-9A-Fa-f]{6}", lambda c: f"var(--{NAMES[c.group(0).upper()]})" if c.group(0).upper() in NAMES else c.group(0),
        m.group(0)), svg)
    root = re.search(r"<svg\b[^>]*>", svg)
    back = '<rect width="100%" height="100%" style="fill:var(--bg)"/>'
    return svg[:root.end()] + "\n" + style_block() + back + svg[root.end():]


if __name__ == "__main__":  # python -I analysis/plate_theme.py chart.svg ...
    import sys
    from pathlib import Path
    for name in sys.argv[1:]:
        path = Path(name)
        path.write_text(apply(path.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
