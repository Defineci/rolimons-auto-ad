"""Generates the extension icons (normal and alert variants) into extension/icons/.

Run by the release workflow when the icons are missing:  python scripts/make_icons.py
Requires Pillow.
"""
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "extension" / "icons"
S = 512
BLUE, SUN, WHITE, CORAL = (42, 60, 240), (255, 212, 59), (255, 255, 255), (255, 93, 115)


def make(alert):
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=120, fill=255)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    img.paste(Image.new("RGB", (S, S), BLUE), (0, 0), mask)
    d = ImageDraw.Draw(img)
    dy = 20 if alert else 0
    d.rectangle([92, 156 + dy, 326, 220 + dy], fill=SUN)
    d.polygon([(318, 100 + dy), (440, 188 + dy), (318, 276 + dy)], fill=SUN)
    d.rectangle([186, 292 + dy, 420, 356 + dy], fill=WHITE)
    d.polygon([(194, 236 + dy), (72, 324 + dy), (194, 412 + dy)], fill=WHITE)
    if alert:
        d.ellipse([262, 4, 508, 250], fill=WHITE)
        d.ellipse([282, 24, 488, 230], fill=CORAL)
        d.rounded_rectangle([372, 62, 398, 148], radius=12, fill=WHITE)
        d.ellipse([371, 166, 399, 194], fill=WHITE)
    return img


OUT.mkdir(parents=True, exist_ok=True)
for name, alert in (("icon", False), ("alert", True)):
    big = make(alert)
    for size in (128, 48, 16):
        big.resize((size, size), Image.LANCZOS).save(OUT / f"{name}{size}.png")
print("icons written to", OUT)
