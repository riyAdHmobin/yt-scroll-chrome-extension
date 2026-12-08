#!/usr/bin/env python3
"""Generate Chrome Web Store listing images into store/.

- store/screenshot-{1,2,3}.png  1280x800  illustrated mockups of a watch page
- store/promo-small-440x280.png  small promo tile
- store/promo-marquee-1400x560.png  marquee banner

The mockups are drawn, not captured: a generic dark video page with
placeholder blocks. They show no YouTube logo or branding on purpose.

Usage: python3 scripts/make_store_assets.py   (needs Pillow and Noto Sans)
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "store"
ICON = ROOT / "extension" / "icons" / "icon-128.png"
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"

K = 2  # supersampling factor: draw at 2x, downscale at the end

GRAD_A = (79, 70, 229)    # indigo (matches the icon)
GRAD_B = (6, 182, 212)    # cyan
ACCENT = (99, 102, 241)
PAGE = (15, 15, 15)
SURFACE = (39, 39, 39)
TEXT_HI = (241, 241, 241)
TEXT_LO = (120, 120, 120)
THUMB_HUES = [
    ((99, 102, 241), (34, 211, 238)), ((244, 114, 182), (251, 191, 36)),
    ((52, 211, 153), (59, 130, 246)), ((167, 139, 250), (236, 72, 153)),
    ((251, 146, 60), (250, 204, 21)), ((45, 212, 191), (16, 185, 129)),
    ((96, 165, 250), (129, 140, 248)), ((248, 113, 113), (251, 146, 60)),
]


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, int(size * K))


def gradient(w, h, a=GRAD_A, b=GRAD_B, angle=45):
    """Diagonal two-color gradient, w x h in final px (returned at K scale)."""
    W, H = w * K, h * K
    side = int((W ** 2 + H ** 2) ** 0.5) + 2
    ramp = Image.linear_gradient("L").resize((side, side)).rotate(angle, expand=True)
    rw, rh = ramp.size
    ramp = ramp.crop(((rw - W) // 2, (rh - H) // 2, (rw + W) // 2, (rh + H) // 2))
    return Image.composite(Image.new("RGBA", (W, H), b + (255,)), Image.new("RGBA", (W, H), a + (255,)), ramp)


class Pen:
    """ImageDraw wrapper taking final-px coordinates and drawing at K scale."""

    def __init__(self, img):
        self.img = img
        self.d = ImageDraw.Draw(img)

    def rr(self, x0, y0, x1, y1, r, fill, outline=None, width=0):
        self.d.rounded_rectangle([x0 * K, y0 * K, x1 * K, y1 * K], radius=r * K, fill=fill,
                                 outline=outline, width=int(width * K))

    def circle(self, cx, cy, r, fill):
        self.d.ellipse([(cx - r) * K, (cy - r) * K, (cx + r) * K, (cy + r) * K], fill=fill)

    def poly(self, pts, fill):
        self.d.polygon([(x * K, y * K) for x, y in pts], fill=fill)

    def text(self, x, y, s, size, fill, bold=False, anchor="la"):
        self.d.text((x * K, y * K), s, font=font(size, bold), fill=fill, anchor=anchor)

    def text_width(self, s, size, bold=False):
        return self.d.textlength(s, font=font(size, bold)) / K

    def paste(self, im, x, y):
        self.img.alpha_composite(im, (int(x * K), int(y * K)))


def line(p, x, y, w, h=10, color=TEXT_LO):
    p.rr(x, y, x + w, y + h, h / 2, color)


def thumb(p, x, y, w, h, i, badge=True):
    a, b = THUMB_HUES[i % len(THUMB_HUES)]
    g = gradient(int(w), int(h), a, b, angle=30 + (i * 37) % 90)
    mask = Image.new("L", g.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, g.size[0] - 1, g.size[1] - 1], radius=8 * K, fill=255)
    g.putalpha(mask)
    p.paste(g, x, y)
    if badge:  # duration badge
        p.rr(x + w - 38, y + h - 20, x + w - 6, y + h - 6, 3, (20, 20, 20))


# --- tall column contents ---------------------------------------------------

def left_column(w):
    """Video, title, channel row, description, comments. Returns (img, height)."""
    rnd = random.Random(1)
    h = 2200
    img = Image.new("RGBA", (w * K, h * K), PAGE + (255,))
    p = Pen(img)
    vh = int(w * 9 / 16)
    thumb(p, 0, 0, w, vh, 0, badge=False)
    cx, cy = w / 2, vh / 2
    p.circle(cx, cy, 34, (255, 255, 255, 255))
    p.poly([(cx - 10, cy - 16), (cx - 10, cy + 16), (cx + 17, cy)], fill=ACCENT)
    p.rr(14, vh - 18, w - 14, vh - 14, 2, (200, 200, 200))
    p.rr(14, vh - 18, 14 + (w - 28) * 0.38, vh - 14, 2, GRAD_B)
    y = vh + 18
    line(p, 0, y, w * 0.82, 16, TEXT_HI); y += 26
    line(p, 0, y, w * 0.5, 16, TEXT_HI); y += 38
    p.circle(20, y + 20, 20, THUMB_HUES[3][0])
    line(p, 52, y + 6, 140, 12, TEXT_HI)
    line(p, 52, y + 26, 90, 9)
    p.rr(210, y + 4, 300, y + 36, 16, TEXT_HI)
    for bx in (w - 250, w - 160, w - 70):
        if bx > 316:  # skip buttons that would overlap Subscribe in narrow mockups
            p.rr(bx, y + 4, bx + 70, y + 36, 16, SURFACE)
    y += 62
    p.rr(0, y, w, y + 150, 12, SURFACE)
    line(p, 16, y + 16, 180, 11, TEXT_HI)
    for i, f in enumerate((0.92, 0.85, 0.95, 0.6, 0.75)):
        line(p, 16, y + 42 + i * 20, (w - 32) * f, 9, (170, 170, 170))
    y += 182
    line(p, 0, y, 130, 14, TEXT_HI)
    p.rr(150, y - 2, 230, y + 16, 9, SURFACE)
    y += 44
    i = 1
    while y < h - 80:
        p.circle(20, y + 20, 20, THUMB_HUES[i % len(THUMB_HUES)][i % 2])
        line(p, 54, y + 4, 110 + rnd.randint(0, 60), 10, TEXT_HI)
        for j in range(rnd.randint(1, 3)):
            line(p, 54, y + 24 + j * 18, (w - 70) * rnd.uniform(0.45, 0.95), 9, (170, 170, 170))
        y += 44 + 18 * (j + 1) + 16
        i += 1
    return img


def right_column(w):
    """Chips row and a long list of recommended-video cards."""
    rnd = random.Random(2)
    h = 2400
    img = Image.new("RGBA", (w * K, h * K), PAGE + (255,))
    p = Pen(img)
    x = 0
    for cw in (48, 74, 66, 90):
        if x + cw > w:
            break
        p.rr(x, 0, x + cw, 30, 8, TEXT_HI if x == 0 else SURFACE)
        x += cw + 10
    y = 44
    tw = min(168, int(w * 0.46))
    th = int(tw * 9 / 16)
    i = 1
    while y < h - th:
        thumb(p, 0, y, tw, th, i)
        tx = tw + 10
        line(p, tx, y + 4, (w - tx) * rnd.uniform(0.8, 1.0), 10, TEXT_HI)
        line(p, tx, y + 22, (w - tx) * rnd.uniform(0.5, 0.8), 10, TEXT_HI)
        line(p, tx, y + 44, (w - tx) * 0.55, 8)
        line(p, tx, y + 60, (w - tx) * 0.4, 8)
        y += th + 14
        i += 1
    return img


def scroll_badge(p, x, y, r=24):
    """Round accent badge with an up/down arrow."""
    p.circle(x, y, r + 3, (255, 255, 255, 255))
    p.circle(x, y, r, ACCENT + (255,))
    a, s = r * 0.42, r * 0.36
    p.poly([(x, y - r * 0.72), (x - a, y - r * 0.72 + s * 1.2), (x + a, y - r * 0.72 + s * 1.2)], (255, 255, 255))
    p.poly([(x, y + r * 0.72), (x - a, y + r * 0.72 - s * 1.2), (x + a, y + r * 0.72 - s * 1.2)], (255, 255, 255))
    p.rr(x - r * 0.12, y - r * 0.3, x + r * 0.12, y + r * 0.3, 1, (255, 255, 255))


# --- browser window mockup --------------------------------------------------

def browser(w, h, left_scroll, right_scroll, badges=True):
    img = Image.new("RGBA", (w * K, h * K), PAGE + (255,))
    p = Pen(img)
    # window chrome
    bar = 44
    p.rr(0, 0, w, bar, 0, (53, 54, 58))
    for i, c in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))):
        p.circle(20 + i * 20, bar / 2, 6, c)
    p.rr(90, 9, w - 20, bar - 9, 13, (32, 33, 36))
    p.text(110, bar / 2, "youtube.com/watch", 13, (189, 193, 198), anchor="lm")
    # masthead (no logo)
    mh = 52
    my = bar
    for k in range(3):
        p.rr(20, my + 18 + k * 7, 40, my + 20 + k * 7, 1, TEXT_HI)
    sw = min(420, w * 0.42)
    p.rr(w / 2 - sw / 2, my + 10, w / 2 + sw / 2, my + 42, 16, (18, 18, 18), outline=(48, 48, 48), width=1)
    p.circle(w - 32, my + mh / 2, 14, THUMB_HUES[2][1])
    # columns
    gap = 24
    top = bar + mh + 12
    vh = h - top
    lw = int((w - 3 * gap) * 0.66)
    rw = w - 3 * gap - lw
    lx, rx = gap, gap * 2 + lw
    lc, rc = left_column(lw), right_column(rw)
    p.paste(lc.crop((0, left_scroll * K, lw * K, (left_scroll + vh) * K)), lx, top)
    p.paste(rc.crop((0, right_scroll * K, rw * K, (right_scroll + vh) * K)), rx, top)
    # sidebar scrollbar (the video column's scrollbar is hidden by the extension)
    rc_h = rc.size[1] / K
    vis = min(vh, h - top)
    tlen = vis * vis / rc_h
    tpos = top + right_scroll / rc_h * vis
    p.rr(w - gap / 2 - 3, tpos, w - gap / 2 + 3, tpos + tlen, 3, (110, 110, 110))
    if badges:
        by = top + min(vh, 470) / 2
        scroll_badge(p, lx + lw - 34, by)
        scroll_badge(p, rx + rw - 30, by + 60)
    return img


def rounded(img, r, top_only=False):
    mask = Image.new("L", img.size, 0)
    w, h = img.size
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1 + (r * K * 2 if top_only else 0)], radius=r * K, fill=255)
    img.putalpha(mask)
    return img


def drop_shadow(canvas, x, y, w, h, r):
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x * K, (y + 10) * K, (x + w) * K, (y + h + 10) * K],
                                         radius=r * K, fill=(15, 23, 42, 110))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24 * K)))


def finish(img, name):
    out = img.resize((img.size[0] // K, img.size[1] // K), Image.LANCZOS).convert("RGB")
    out.save(OUT / name, optimize=True)
    print(f"wrote {OUT / name} {out.size[0]}x{out.size[1]}")


# --- assets -------------------------------------------------------------------

SCREENSHOTS = [
    ("Two columns. Two scrollbars.",
     "The video side and the sidebar on YouTube watch pages scroll on their own.", 120, 380),
    ("Read the comments, keep the sidebar where it is",
     "Scroll deep into comments without dragging the recommendations along.", 780, 0),
    ("Browse recommendations, keep the video in view",
     "Dig through the sidebar while the player stays on screen.", 0, 980),
]


def screenshot(n, title, sub, ls, rs):
    W, H = 1280, 800
    c = gradient(W, H)
    p = Pen(c)
    p.text(W / 2, 62, title, 40, (255, 255, 255), bold=True, anchor="mm")
    p.text(W / 2, 112, sub, 21, (255, 255, 255, 225), anchor="mm")
    bw, bh, bx, by = 1120, 650, 80, 170
    drop_shadow(c, bx, by, bw, bh, 14)
    p.paste(rounded(browser(bw, bh, ls, rs), 14, top_only=True), bx, by)
    finish(c, f"screenshot-{n}.png")


def small_tile():
    W, H = 440, 280
    c = gradient(W, H)
    p = Pen(c)
    icon = Image.open(ICON).convert("RGBA").resize((112 * K, 112 * K), Image.LANCZOS)
    p.paste(icon, 22, 84)
    p.text(146, 104, "Split Scroll", 38, (255, 255, 255), bold=True)
    p.text(148, 152, "for YouTube", 22, (255, 255, 255, 230))
    p.text(148, 192, "Video and sidebar,", 16, (255, 255, 255, 215))
    p.text(148, 214, "each scrolls on its own", 16, (255, 255, 255, 215))
    finish(c, "promo-small-440x280.png")


def marquee():
    W, H = 1400, 560
    c = gradient(W, H)
    p = Pen(c)
    icon = Image.open(ICON).convert("RGBA").resize((96 * K, 96 * K), Image.LANCZOS)
    p.paste(icon, 72, 120)
    p.text(84, 236, "Split Scroll", 62, (255, 255, 255), bold=True)
    p.text(88, 318, "for YouTube", 32, (255, 255, 255, 235))
    p.text(88, 384, "Scroll the video and the sidebar", 22, (255, 255, 255, 220))
    p.text(88, 414, "on watch pages independently.", 22, (255, 255, 255, 220))
    bw, bh, bx, by = 760, 520, 580, 70
    drop_shadow(c, bx, by, bw, bh, 14)
    p.paste(rounded(browser(bw, bh, 120, 380), 14, top_only=True), bx, by)
    finish(c, "promo-marquee-1400x560.png")


def main():
    OUT.mkdir(exist_ok=True)
    for n, (t, s, ls, rs) in enumerate(SCREENSHOTS, 1):
        screenshot(n, t, s, ls, rs)
    small_tile()
    marquee()


if __name__ == "__main__":
    main()
