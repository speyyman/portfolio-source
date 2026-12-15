"""Draw the site icon (a small version of the cover wall) as SVG, ICO, PNG and the web manifest.
Run from the site folder: python -I scripts/icons.py"""
import json
import struct
import zlib
from pathlib import Path

PUBLIC = Path(__file__).resolve().parents[1] / "public"
BG, TEAL, GOLD, PAPER = "#0c0c0c", "#2e6670", "#c9a362", "#e4dfd3"
# (x, y, width, height, colour): one wide tile over two small ones, on a 32 grid and a 16 grid.
MARK_32 = [(3, 3, 26, 14, TEAL), (3, 19, 12, 10, GOLD), (17, 19, 12, 10, PAPER)]
MARK_16 = [(2, 2, 12, 6, TEAL), (2, 9, 5, 5, GOLD), (9, 9, 5, 5, PAPER)]
NAME = "Saeed Peyman"


def rgb(hex_colour):
    return bytes.fromhex(hex_colour[1:])


def png(size, mark, grid, inset=0.0):
    """A square PNG. inset is the share of each edge left as plain background around the mark."""
    pixels = [bytearray(rgb(BG) * size) for _ in range(size)]
    scale = size * (1 - 2 * inset) / grid
    for x, y, w, h, colour in mark:
        x0, x1 = round(size * inset + x * scale), round(size * inset + (x + w) * scale)
        for row in range(round(size * inset + y * scale), round(size * inset + (y + h) * scale)):
            pixels[row][x0 * 3:x1 * 3] = rgb(colour) * (x1 - x0)

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    raw = b"".join(b"\x00" + bytes(row) for row in pixels)
    head = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def ico(images):
    """An .ico holding PNG images, given as [(size, png bytes)]."""
    out = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    for size, data in images:
        out += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    return out + b"".join(data for _, data in images)


def main():
    rects = "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>' for x, y, w, h, c in MARK_32)
    (PUBLIC / "favicon.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" fill="{BG}"/>{rects}</svg>\n',
        encoding="utf-8", newline="\n")
    (PUBLIC / "favicon.ico").write_bytes(ico([(16, png(16, MARK_16, 16)), (32, png(32, MARK_32, 32)), (48, png(48, MARK_32, 32))]))
    (PUBLIC / "apple-touch-icon.png").write_bytes(png(180, MARK_32, 32, inset=0.06))
    for size in (192, 512):
        (PUBLIC / f"icon-{size}.png").write_bytes(png(size, MARK_32, 32))
    (PUBLIC / "icon-maskable-512.png").write_bytes(png(512, MARK_32, 32, inset=0.15))
    icons = [{"src": f"/icon-{s}.png", "sizes": f"{s}x{s}", "type": "image/png"} for s in (192, 512)]
    icons.append({"src": "/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"})
    manifest = {"name": NAME, "short_name": NAME, "start_url": "/", "display": "browser",
                "background_color": BG, "theme_color": BG, "icons": icons}
    (PUBLIC / "site.webmanifest").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
