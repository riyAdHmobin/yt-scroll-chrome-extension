#!/usr/bin/env python3
"""Generate the extension icons (extension/icons/icon-{16,32,48,128}.png).

Design: an indigo-to-cyan tile holding two white panels, a wide one (the video
column) and a narrow one (the sidebar). Their contents are scrolled to different
positions and each has its own scroll thumb at a different height, showing two
areas that scroll separately. 16/32 px use a simplified drawing so they stay
crisp. YouTube's logo and red are avoided on purpose (store branding policy).

Usage: python3 scripts/make_icons.py   (needs Pillow)
"""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

S = 1024  # draw large, then downscale for clean antialiasing
OUT = Path(__file__).resolve().parent.parent / "extension" / "icons"

GRAD_A = (79, 70, 229)    # indigo, top-left
GRAD_B = (6, 182, 212)    # cyan, bottom-right
PANEL = (255, 255, 255, 255)
MEDIA = (99, 102, 241, 255)       # video / thumbnail blocks
MEDIA_LIGHT = (165, 180, 252, 255)
LINE = (203, 213, 225, 255)       # text lines
THUMB = (14, 165, 233, 255)       # scroll thumbs


def gradient_tile(box, radius):
    """Diagonal gradient clipped to a rounded square."""
    ramp = Image.linear_gradient("L").resize((S, S)).rotate(45, expand=True)
    w, h = ramp.size
    ramp = ramp.crop(((w - S) // 2, (h - S) // 2, (w + S) // 2, (h + S) // 2))
    tile = Image.composite(Image.new("RGB", (S, S), GRAD_B), Image.new("RGB", (S, S), GRAD_A), ramp)
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle(box, radius=radius, fill=255)
    out = tile.convert("RGBA")
    out.putalpha(mask)
    return out


def panel_layer(box, radius, draw_content):
    """A white panel whose content is clipped to its rounded shape."""
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle(box, radius=radius, fill=PANEL)
    content = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw_content(ImageDraw.Draw(content))
    clip = Image.new("L", (S, S), 0)
    ImageDraw.Draw(clip).rounded_rectangle(box, radius=radius, fill=255)
    content.putalpha(ImageChops.multiply(content.getchannel("A"), clip))
    layer.alpha_composite(content)
    return layer


def shadow(boxes, radius):
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    for x0, y0, x1, y1 in boxes:
        d.rounded_rectangle([x0, y0 + S * 0.015, x1, y1 + S * 0.015], radius=radius, fill=(15, 23, 42, 90))
    return sh.filter(ImageFilter.GaussianBlur(S * 0.02))


def draw(detailed):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # ~1/16 transparent margin, like Chrome's own icon grid (128 px -> 8 px).
    pad = S * (0.0625 if detailed else 0.03)
    img.alpha_composite(gradient_tile([pad, pad, S - pad, S - pad], radius=S * 0.22))

    m = S * (0.20 if detailed else 0.17)
    top, bottom = m, S - m
    gap = S * 0.05
    left = (m, top, m + (S - 2 * m - gap) * 0.64, bottom)
    right = (left[2] + gap, top, S - m, bottom)
    r = S * (0.05 if detailed else 0.06)
    img.alpha_composite(shadow([left, right], r))

    tw = S * (0.022 if detailed else 0.08)  # scroll thumb width
    thumb = THUMB if detailed else MEDIA  # darker thumbs survive downscaling
    ti = S * (0.022 if detailed else 0.035)  # thumb inset from panel edge

    def left_content(d):
        x0, y0, x1, y1 = left
        cx1 = x1 - ti - tw - S * 0.025  # keep content clear of the thumb
        cx0 = x0 + S * 0.035
        if detailed:
            # Scrolled down: the video block is cut off at the top.
            d.rounded_rectangle([cx0, y0 - S * 0.06, cx1, y0 + S * 0.15], radius=S * 0.025, fill=MEDIA)
            y = y0 + S * 0.21
            for frac in (1.0, 0.8, 1.0, 0.6, 0.9, 0.7):
                d.rounded_rectangle([cx0, y, cx0 + (cx1 - cx0) * frac, y + S * 0.03], radius=S * 0.015, fill=LINE)
                y += S * 0.07
        # Thumb low: this column is scrolled far down.
        th = (y1 - y0) * 0.34
        d.rounded_rectangle([x1 - ti - tw, y1 - ti - th, x1 - ti, y1 - ti], radius=tw / 2, fill=thumb)

    def right_content(d):
        x0, y0, x1, y1 = right
        cx1 = x1 - ti - tw - S * 0.02
        cx0 = x0 + S * 0.03
        if detailed:
            # Near the top: list of thumbnail rows, starting just under the edge.
            y = y0 + S * 0.035
            for i in range(5):
                d.rounded_rectangle([cx0, y, cx1, y + S * 0.075], radius=S * 0.018,
                                    fill=MEDIA if i % 2 == 0 else MEDIA_LIGHT)
                d.rounded_rectangle([cx0, y + S * 0.09, cx0 + (cx1 - cx0) * 0.7, y + S * 0.11],
                                    radius=S * 0.01, fill=LINE)
                y += S * 0.145
        # Thumb high: this column is near the top.
        th = (y1 - y0) * 0.3
        d.rounded_rectangle([x1 - ti - tw, y0 + ti, x1 - ti, y0 + ti + th], radius=tw / 2, fill=thumb)

    img.alpha_composite(panel_layer(left, r, left_content))
    img.alpha_composite(panel_layer(right, r, right_content))
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    full, simple = draw(detailed=True), draw(detailed=False)
    for size in (16, 32, 48, 128):
        src = full if size >= 48 else simple
        src.resize((size, size), Image.LANCZOS).save(OUT / f"icon-{size}.png")
        print(f"wrote {OUT / f'icon-{size}.png'}")


if __name__ == "__main__":
    main()
