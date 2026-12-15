#!/usr/bin/env python3
"""Generate the 1200x630 social preview image (og:image / twitter:image).

Styled after Neovim with the Tokyo Night colorscheme to match the site:
neo-tree pane, bufferline tab, numbered buffer, "~" lines and a lualine
status line. Name, headline and location come from resume.yml, so re-run
this after changing basics:

    python lib/make_banner.py            # writes web/static/banner.png
"""
import argparse
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent

# Tokyo Night palette (keep in sync with web/src/styles/variables.scss)
BG = "#1a1b26"
BG_DARK = "#16161e"
SELECTED = "#283457"
STATUS_BG = "#1f2335"
STATUS_MID = "#3b4261"
LINE_NR = "#4a5170"
TILDE = "#3d59a1"
FG = "#c0caf5"
FG_DARK = "#a9b1d6"
DIM = "#9aa5ce"
BLUE = "#7aa2f7"
CYAN = "#7dcfff"
MAGENTA = "#bb9af7"
GREEN = "#9ece6a"
ORANGE = "#ff9e64"
COMMENT = "#565f89"

# Short stack line shown under the headline
STACK = ["C#", "ASP.NET Core", "Blazor", "Angular", "SQL Server"]
SITE = "cv.robertovallado.dev"
TREE = ["resume.yml", "intro.md", "experience.md", "achievements.md", "skills.md",
        "how-i-work.md", "contact.md"]  # same files as the site's neo-tree

W, H = 1200, 630


def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    """Fira Mono (the site font) if node_modules is installed, else Roboto."""
    fira = ROOT / f"web/node_modules/@fontsource/fira-mono/files/fira-mono-latin-{weight}-normal.woff"
    roboto = ROOT / ("tex/fonts/Roboto-Bold.ttf" if weight == "700" else "tex/fonts/Roboto-Regular.ttf")
    for path in (fira, roboto):
        try:
            return ImageFont.truetype(str(path), size)
        except OSError:
            continue
    raise SystemExit("No usable font found (install web deps or keep tex/fonts)")


def wrap(draw, parts, fnt, max_w, sep=" · "):
    """Join parts with sep, breaking lines only between parts."""
    lines, cur = [], ""
    for p in parts:
        trial = p if not cur else cur + sep + p
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = p
    lines.append(cur)
    return lines


def file_icon(d, x, cy, name):
    """Small devicon-style marker like the site's: orange gear for .yml, cyan "M" badge for .md."""
    if name.endswith(".yml"):
        d.ellipse([x, cy - 8, x + 16, cy + 8], fill=ORANGE)
        d.ellipse([x + 5, cy - 3, x + 11, cy + 3], fill=BG_DARK)
    else:
        d.rounded_rectangle([x, cy - 8, x + 20, cy + 8], radius=3, fill=CYAN)
        d.text((x + 10, cy), "M", font=font("700", 13), fill=BG_DARK, anchor="mm")


def arrow(d, x, top, h, color, w=12):
    """Powerline-style separator pointing right, starting at x."""
    d.polygon([(x, top), (x + w, top + h // 2), (x, top + h)], fill=color)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--resume", default=str(ROOT / "resume.yml"))
    ap.add_argument("--output", default=str(ROOT / "web/static/banner.png"))
    args = ap.parse_args()

    basics = yaml.safe_load(Path(args.resume).read_text(encoding="utf-8"))["basics"]
    name = basics["name"]
    headline = [s.strip() for s in basics["headline"].split("·")]
    location = basics.get("location", {}).get("address", "").replace(", Canada", "")

    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    tree_w, tabs_h, status_h = 280, 44, 36
    small = font("400", 19)

    # --- neo-tree pane
    d.rectangle([0, 0, tree_w, H], fill=BG_DARK)
    d.text((24, 34), "~/cv", font=font("700", 20), fill=BLUE, anchor="lm")
    y = 72
    first_y = y
    for i, f in enumerate(TREE):
        if f == "resume.yml":
            d.rectangle([0, y - 15, tree_w, y + 15], fill=SELECTED)
        # tree guide: vertical rail + tick (drawn; box-drawing glyphs aren't in the font subset)
        d.line([(32, y), (44, y)], fill=LINE_NR, width=2)
        file_icon(d, 50, y, f)
        d.text((80, y), f, font=small, fill=FG if f == "resume.yml" else FG_DARK, anchor="lm")
        last_y = y
        y += 32
    d.line([(32, first_y - 14), (32, last_y)], fill=LINE_NR, width=2)

    # --- bufferline
    d.rectangle([tree_w, 0, W, tabs_h], fill=BG_DARK)
    tab_label = "resume.yml"
    tab_w = int(d.textlength(tab_label, font=small)) + 82
    d.rectangle([tree_w, 0, tree_w + tab_w, tabs_h], fill=BG)
    d.rectangle([tree_w, 0, tree_w + 3, tabs_h], fill=BLUE)
    file_icon(d, tree_w + 24, tabs_h // 2, tab_label)
    d.text((tree_w + 50, tabs_h // 2), tab_label, font=small, fill=FG, anchor="lm")

    # --- lualine
    top = H - status_h
    d.rectangle([0, top, W, H], fill=STATUS_BG)
    mode_font = font("700", 19)
    x = 0
    mode_w = int(d.textlength("NORMAL", font=mode_font)) + 36
    d.rectangle([x, top, x + mode_w, H], fill=BLUE)
    d.text((x + 18, top + status_h // 2), "NORMAL", font=mode_font, fill=BG_DARK, anchor="lm")
    x += mode_w
    branch_w = int(d.textlength("main", font=small)) + 46
    d.rectangle([x, top, x + branch_w, H], fill=STATUS_MID)
    arrow(d, x, top, status_h, BLUE)
    d.text((x + 26, top + status_h // 2), "main", font=small, fill=BLUE, anchor="lm")
    x += branch_w
    arrow(d, x, top, status_h, STATUS_MID)
    d.text((x + 26, top + status_h // 2), "resume.yml", font=small, fill=FG, anchor="lm")
    site_w = int(d.textlength(SITE, font=small)) + 40
    d.rectangle([W - site_w, top, W, H], fill=STATUS_MID)
    d.text((W - 20, top + status_h // 2), SITE, font=small, fill=BLUE, anchor="rm")
    d.text((W - site_w - 18, top + status_h // 2), "en · utf-8 · unix", font=small, fill=DIM, anchor="rm")

    # --- buffer: numbered lines, then "~"
    gutter_x = tree_w + 58
    x = gutter_x + 30
    max_w = W - x - 50
    num_font = font("400", 19)
    name_font = font("700", 72)
    head_font = font("500", 30)
    stack_font = font("400", 25)
    comment_font = font("400", 23)

    rows = []  # (segments, font, height)
    rows.append(([("# curriculum vitae", COMMENT)], comment_font, 46))
    rows.append(([(name, FG)], name_font, 96))
    for line in wrap(d, headline, head_font, max_w):
        rows.append(([(line, MAGENTA)], head_font, 46))
    rows.append((None, None, 22))
    stack = STACK + ([location] if location else [])
    for line in wrap(d, stack, stack_font, max_w):
        rows.append(([(line, GREEN)], stack_font, 38))

    total = sum(r[2] for r in rows)
    y = tabs_h + 34
    for n, (segs, fnt, h) in enumerate(rows, start=1):
        cy = y + h // 2
        d.text((gutter_x, cy), str(n), font=num_font, fill=ORANGE if n == 2 else LINE_NR, anchor="rm")
        if segs:
            cx = x
            for text, color in segs:
                d.text((cx, cy), text, font=fnt, fill=color, anchor="lm")
                cx += d.textlength(text, font=fnt)
        y += h
    y += 14
    while y < top - 24:
        d.text((x - 6, y + 12), "~", font=num_font, fill=TILDE, anchor="lm")
        y += 30

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, optimize=True)
    print(f"wrote {out} ({W}x{H})")


if __name__ == "__main__":
    main()
