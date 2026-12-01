"""Кошачьи ассеты, рисуем кодом на Pillow (без внешних картинок)."""
from __future__ import annotations

import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
ORANGE = (255, 163, 67)
LIGHT = (255, 200, 130)
DARK = (52, 40, 46)
PINK = (255, 138, 158)


def _gradient(size, top, bottom):
    img = Image.new("RGB", size)
    px = img.load()
    for y in range(size[1]):
        t = y / max(1, size[1] - 1)
        c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        for x in range(size[0]):
            px[x, y] = c
    return img


def _cat(d, cx, cy, s):
    """Кот: морда, уши, глаза, нос, улыбка, усы."""
    r = int(52 * s)
    w = max(1, int(2 * s))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ORANGE)
    d.polygon([(cx - r, cy - r // 3), (cx - r - 14 * s, cy - r - 46 * s),
               (cx - r // 3, cy - r + 6 * s)], fill=ORANGE)
    d.polygon([(cx + r, cy - r // 3), (cx + r + 14 * s, cy - r - 46 * s),
               (cx + r // 3, cy - r + 6 * s)], fill=ORANGE)
    d.polygon([(cx - r + 6 * s, cy - r - 12 * s), (cx - r - 4 * s, cy - r - 36 * s),
               (cx - r // 3, cy - r - 14 * s)], fill=PINK)
    d.polygon([(cx + r - 6 * s, cy - r - 12 * s), (cx + r + 4 * s, cy - r - 36 * s),
               (cx + r // 3, cy - r - 14 * s)], fill=PINK)
    for dx in (-22, 22):
        x = cx + dx * s
        d.ellipse((x - 10 * s, cy - 12 * s, x + 10 * s, cy + 12 * s), fill="white")
        d.ellipse((x - 4 * s, cy - 4 * s, x + 4 * s, cy + 9 * s), fill=DARK)
        d.ellipse((x - 2 * s, cy - 3 * s, x, cy), fill="white")
    d.polygon([(cx - 9 * s, cy + 15 * s), (cx + 9 * s, cy + 15 * s), (cx, cy + 25 * s)], fill=PINK)
    d.arc((cx - 32 * s, cy + 6 * s, cx, cy + 38 * s), 10, 170, fill=DARK, width=w)
    d.arc((cx, cy + 6 * s, cx + 32 * s, cy + 38 * s), 10, 170, fill=DARK, width=w)
    for dy in (-6, 2, 10):
        d.line((cx - r + 4 * s, cy + dy * s, cx - r - 36 * s, cy + (dy - 8) * s), fill=LIGHT, width=w)
        d.line((cx + r - 4 * s, cy + dy * s, cx + r + 36 * s, cy + (dy - 8) * s), fill=LIGHT, width=w)


def make_banner():
    w, h = 900 * 2, 220 * 2
    img = _gradient((w, h), (22, 24, 38), (45, 30, 52))
    d = ImageDraw.Draw(img)
    _cat(d, 130 * 2, 125 * 2, 1.1 * 2)
    bars = [(ORANGE, 90), ((95, 200, 150), 150), (PINK, 120)]
    for i, (color, height) in enumerate(bars):
        x = 430 * 2 + i * 135 * 2
        y0 = 175 * 2
        d.rounded_rectangle((x, y0 - height * 2, x + 90 * 2, y0), radius=12 * 2, fill=(40, 42, 58))
        d.rounded_rectangle((x + 10 * 2, y0 - (height - 20) * 2, x + 80 * 2, y0 - 10 * 2),
                            radius=8 * 2, fill=color)
    img.resize((900, 220), Image.LANCZOS).save(os.path.join(ASSETS, "cat_banner.png"))


def make_icon():
    w = 256 * 2
    img = Image.new("RGB", (w, w), (22, 24, 38))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((8 * 2, 8 * 2, w - 8 * 2, w - 8 * 2), radius=44 * 2, fill=(38, 40, 58))
    _cat(d, w // 2, w // 2 + 8 * 2, 1.2 * 2)
    small = img.resize((256, 256), Image.LANCZOS)
    small.save(os.path.join(ASSETS, "cat_icon.png"))
    small.save(os.path.join(ASSETS, "cat_icon.ico"),
               sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])


if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    make_banner()
    make_icon()
    print("assets ok:", os.listdir(ASSETS))
