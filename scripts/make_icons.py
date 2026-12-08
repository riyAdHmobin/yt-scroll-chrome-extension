#!/usr/bin/env python3
"""Generate the extension icons (extension/icons/icon-{16,32,48,128}.png).

The icon shows a wide left column and a narrow right column, each with its own
up/down arrow: two areas scrolling separately. It avoids YouTube's logo and
colors on purpose (Chrome Web Store branding policy).

Usage: python3 scripts/make_icons.py   (needs Pillow)
"""
from pathlib import Path

from PIL import Image, ImageDraw

S = 1024  # draw large, then downscale for clean antialiasing
OUT = Path(__file__).resolve().parent.parent / "extension" / "icons"

BG = (32, 36, 48, 255)
PANEL = (236, 239, 244, 255)
ACCENT = (64, 156, 255, 255)


def arrow_pair(d, cx, top, bottom, w):
    """Up arrow at top, down arrow at bottom, joined by a shaft."""
    h = w * 0.8
    d.polygon([(cx, top), (cx - w / 2, top + h), (cx + w / 2, top + h)], fill=ACCENT)
    d.polygon([(cx, bottom), (cx - w / 2, bottom - h), (cx + w / 2, bottom - h)], fill=ACCENT)
    sw = w * 0.32
    d.rectangle([cx - sw / 2, top + h - 2, cx + sw / 2, bottom - h + 2], fill=ACCENT)


def draw():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # 128px icons should have ~16px transparent padding -> 1/8 of the size.
    pad = S // 8
    d.rounded_rectangle([pad, pad, S - pad, S - pad], radius=S * 0.14, fill=BG)

    inner, gap = pad + S * 0.07, S * 0.05
    top, bottom = inner, S - inner
    left_r = inner + (S - 2 * inner - gap) * 0.62
    right_l = left_r + gap
    r = S * 0.05
    d.rounded_rectangle([inner, top, left_r, bottom], radius=r, fill=PANEL)
    d.rounded_rectangle([right_l, top, S - inner, bottom], radius=r, fill=PANEL)

    m = S * 0.07
    arrow_pair(d, (inner + left_r) / 2, top + m, bottom - m, S * 0.17)
    arrow_pair(d, (right_l + S - inner) / 2, top + m, bottom - m, S * 0.12)
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    big = draw()
    for size in (16, 32, 48, 128):
        big.resize((size, size), Image.LANCZOS).save(OUT / f"icon-{size}.png")
        print(f"wrote {OUT / f'icon-{size}.png'}")


if __name__ == "__main__":
    main()
