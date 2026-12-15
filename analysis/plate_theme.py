"""Make a chart written with the dark colours follow the reader's light or dark setting.

apply() swaps each known colour for a CSS variable, then adds both palettes and a background to the SVG.
Readers whose browser ignores the setting inside images (older Safari) get the complete dark chart."""
import re

# name: (dark, light). The dark values are the ones the build scripts write.
PALETTE = {
    "bg": ("#161615", "#E9E5DC"), "ink": ("#ECE7DC", "#141414"), "ink2": ("#BBB5A8", "#46423B"),
    "rule": ("#33312C", "#D2CCBF"), "rs": ("#4D4A43", "#9D968A"), "band": ("#242321", "#DFDACE"),
    "rec": ("#C9A362", "#8F6A1E"), "met": ("#94B3A2", "#3F6F58"), "img": ("#BD8D91", "#94545B"),
    "neu": ("#7B766B", "#77726A"),
}
NAMES = {dark: name for name, (dark, _) in PALETTE.items()} | {"#1A1A19": "bg"}


def style_block():
    dark = "".join(f"--{n}:{d};" for n, (d, _) in PALETTE.items())
    light = "".join(f"--{n}:{v};" for n, (_, v) in PALETTE.items())
    return f"<style>:root{{{dark}}}@media (prefers-color-scheme:light){{:root{{{light}}}}}</style>"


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
