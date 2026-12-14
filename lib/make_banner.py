#!/usr/bin/env python3
"""Generate the 1200x630 social preview image (og:image / twitter:image).

Styled after VS Code "Dark+" to match the site. Name, headline and location
come from resume.yml, so re-run this after changing basics:

    python lib/make_banner.py            # writes web/static/banner.png
"""
import argparse
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent

# Dark+ palette (keep in sync with web/src/styles/variables.scss)
BG = "#1e1e1e"
SIDEBAR = "#252526"
ACTIVITY = "#333333"
TABS = "#2d2d2d"
BORDER = "#3c3c3c"
STATUS = "#007acc"
TEXT = "#d4d4d4"
DIM = "#858585"
WHITE = "#ffffff"
KEYWORD = "#569cd6"
STRING = "#ce9178"
COMMENT = "#6a9955"
FOCUS = "#007fd4"

# Short stack line shown under the headline
STACK = ["C#", "ASP.NET Core", "Blazor", "Angular", "SQL Server"]
SITE = "cv.robertovallado.dev"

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

    activity_w, tabs_h, status_h = 56, 48, 34

    # Activity bar + tab strip + status bar
    d.rectangle([0, 0, activity_w, H], fill=ACTIVITY)
    d.rectangle([activity_w, 0, W, tabs_h], fill=TABS)
    tab_font = font("400", 20)
    tab_label = "resume.yml"
    tab_w = int(d.textlength(tab_label, font=tab_font)) + 56
    d.rectangle([activity_w, 0, activity_w + tab_w, tabs_h], fill=BG)
    d.rectangle([activity_w, 0, activity_w + tab_w, 2], fill=FOCUS)
    d.text((activity_w + 28, tabs_h // 2), tab_label, font=tab_font, fill=WHITE, anchor="lm")
    d.line([activity_w + tab_w, tabs_h - 1, W, tabs_h - 1], fill=BORDER)
    # Active indicator on the activity bar
    d.rectangle([0, 70, 3, 110], fill=WHITE)
    for i, y in enumerate((90, 150, 210)):
        d.rounded_rectangle([18, y - 10, activity_w - 18, y + 10], radius=3,
                            outline=WHITE if i == 0 else DIM, width=2)

    d.rectangle([0, H - status_h, W, H], fill=STATUS)
    sfont = font("400", 18)
    d.text((activity_w + 20, H - status_h // 2), "main", font=sfont, fill=WHITE, anchor="lm")
    d.text((W - 24, H - status_h // 2), SITE, font=sfont, fill=WHITE, anchor="rm")

    # Editor content with a line-number gutter
    gutter_x = activity_w + 52
    x = gutter_x + 40
    max_w = W - x - 60
    num_font = font("400", 20)

    name_font = font("700", 78)
    head_font = font("500", 32)
    stack_font = font("400", 26)
    comment_font = font("400", 24)

    rows = []  # (text_or_segments, font, height)
    rows.append(([("// " + "curriculum vitae", COMMENT)], comment_font, 50))
    rows.append(([(name, WHITE)], name_font, 104))
    for line in wrap(d, headline, head_font, max_w):
        rows.append(([(line, KEYWORD)], head_font, 48))
    rows.append((None, None, 26))
    stack = STACK + ([location] if location else [])
    for line in wrap(d, stack, stack_font, max_w):
        rows.append(([(line, STRING)], stack_font, 40))

    total = sum(r[2] for r in rows)
    y = tabs_h + (H - tabs_h - status_h - total) // 2
    for n, (segs, fnt, h) in enumerate(rows, start=1):
        cy = y + h // 2
        d.text((gutter_x, cy), str(n), font=num_font, fill=DIM, anchor="rm")
        if segs:
            cx = x
            for text, color in segs:
                d.text((cx, cy), text, font=fnt, fill=color, anchor="lm")
                cx += d.textlength(text, font=fnt)
        y += h

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, optimize=True)
    print(f"wrote {out} ({W}x{H})")


if __name__ == "__main__":
    main()
