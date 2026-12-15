#!/usr/bin/env python3
"""Generate the site favicon in the Neovim Tokyo Night style.

A rounded Tokyo Night square with a blue ">" prompt and a green block cursor,
drawn large and downsampled so it stays crisp at 16px.

    python lib/make_favicon.py   # writes web/static/favicon.png and favicon.ico
"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent

# Tokyo Night (keep in sync with web/src/styles/variables.scss)
BG = "#1a1b26"
BORDER = "#3d59a1"
BLUE = "#7aa2f7"
GREEN = "#9ece6a"

SIZE = 512
SCALE = 4  # supersampling factor for smooth edges


def draw(size: int) -> Image.Image:
    s = size * SCALE
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    u = s / 32  # design grid: 32 x 32 units

    # rounded square with a thin blue border
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=7 * u, fill=BORDER)
    d.rounded_rectangle([1.25 * u, 1.25 * u, s - 1 - 1.25 * u, s - 1 - 1.25 * u], radius=6 * u, fill=BG)

    # ">" prompt
    w = 3.4 * u
    d.line([(7 * u, 9 * u), (14 * u, 16 * u), (7 * u, 23 * u)], fill=BLUE, width=int(w), joint="curve")
    for x, y in ((7 * u, 9 * u), (14 * u, 16 * u), (7 * u, 23 * u)):
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=BLUE)

    # block cursor (Neovim normal mode)
    d.rounded_rectangle([17 * u, 18.5 * u, 25 * u, 23.5 * u], radius=0.8 * u, fill=GREEN)

    return img.resize((size, size), Image.LANCZOS)


def main():
    static = ROOT / "web/static"
    big = draw(SIZE)
    big.save(static / "favicon.png", optimize=True)
    # .ico with the sizes browsers and Windows ask for, each drawn at its own size
    sizes = [16, 32, 48, 64]
    icons = [draw(n) for n in sizes]
    icons[-1].save(static / "favicon.ico", sizes=[(n, n) for n in sizes], append_images=icons[:-1])
    print(f"wrote {static / 'favicon.png'} ({SIZE}px) and favicon.ico ({', '.join(map(str, sizes))}px)")


if __name__ == "__main__":
    main()
