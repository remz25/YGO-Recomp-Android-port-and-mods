"""Draws the pictures for the Steam library into art/, from the 1280x720 originals of our own card pictures and the font Cinzel (OFL):

    python3 steamdeck/draw_art.py folder_with_originals Cinzel.ttf
"""
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

SOURCE, FONT = Path(sys.argv[1]), sys.argv[2]
OUT = Path(__file__).parent / "art"
GOLD, NIGHT = ((255, 240, 190), (224, 160, 60)), (16, 10, 30)


def picture(name, w, h, x=0.5, y=0.5):
    """Fills w x h with the picture; x, y: the part that stays in the middle."""
    im = Image.open(SOURCE / f"{name}.png").convert("RGB")
    k = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    left, top = round((im.width - w) * x), round((im.height - h) * y)
    return im.crop((left, top, left + w, top + h))


def ramp(w, h, stops, vertical=True):
    n = h if vertical else w
    line = Image.new("L", (1, n) if vertical else (n, 1))
    for i in range(n):
        t = i / (n - 1)
        for (a, va), (b, vb) in zip(stops, stops[1:]):
            if a <= t <= b:
                line.putpixel((0, i) if vertical else (i, 0), round(255 * (va + (vb - va) * (t - a) / (b - a or 1))))
                break
    return line.resize((w, h))


def title(width):
    """The name in gold on nothing, `width` wide."""
    lines, W = (("YU-GI-OH!", 210, 900), ("WORLD CHAMPIONSHIP", 84, 700), ("TOURNAMENT 2004", 100, 700)), 1200
    mask, y = Image.new("L", (W, 520)), 10
    for text, size, weight in lines:
        font = ImageFont.truetype(FONT, size)
        font.set_variation_by_axes([weight])
        box = font.getbbox(text)
        ImageDraw.Draw(mask).text(((W - box[2] - box[0]) / 2, y - box[1]), text, 255, font)
        y += box[3] - box[1] + 26
    mask = mask.crop((0, 0, W, y + 10))
    shine = Image.composite(Image.new("RGB", mask.size, GOLD[0]), Image.new("RGB", mask.size, GOLD[1]),
                            ramp(*mask.size, ((0, 1), (0.36, 0.1), (0.37, 1), (0.68, 0.3), (0.69, 1), (1, 0))))
    edge = mask.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.5))
    glow = ImageEnhance.Brightness(mask.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(14))).enhance(0.8)
    out = Image.new("RGBA", mask.size, NIGHT + (0,))
    out.putalpha(ImageChops.lighter(edge, glow))
    out.paste(shine, (0, 0), mask)
    out.putalpha(ImageChops.lighter(out.getchannel("A"), mask))
    out = out.crop(out.getbbox())
    return out.resize((width, round(out.height * width / out.width)), Image.LANCZOS)


def darker(im, stops, vertical=True):
    return Image.composite(Image.new("RGB", im.size, NIGHT), im, ramp(*im.size, stops, vertical))


def side_by_side(w, h, parts, soft):
    """Pictures next to each other, each fading into the next."""
    out = Image.new("RGB", (w, h))
    for i, (name, x, y, left, right) in enumerate(parts):
        im = picture(name, right - left, h, x, y)
        mask = ramp(right - left, h, ((0, 0 if i else 1), (soft / (right - left), 1), (1, 1)), False)
        out.paste(im, (left, 0), mask)
    return out


OUT.mkdir(exist_ok=True)
cover = darker(picture("draconic_world_emperor", 600, 900, 0.47, 0.5), ((0, 0), (0.55, 0), (0.78, 0.8), (1, 0.95)))
name = title(540)
cover.paste(name, (30, 890 - name.height), name)
cover.save(OUT / "cover.jpg", quality=92)

three = lambda w, h, soft: side_by_side(w, h, (("infernal_sun_dragon", 0.45, 0.35, 0, round(w * .42)), ("draconic_world_emperor", 0.47, 0.3, round(w * .30), round(w * .74)),
                                               ("heavens_tempest_phoenix", 0.45, 0.2, round(w * .64), w)), soft)
wide = darker(three(920, 430, 110), ((0, 0), (0.45, 0.05), (0.75, 0.75), (1, 0.92)))
name = title(470)
wide.paste(name, (225, 425 - name.height), name)
wide.save(OUT / "wide.jpg", quality=92)
darker(three(1920, 620, 230), ((0, 0), (0.6, 0), (1, 0.6))).save(OUT / "hero.jpg", quality=90)
title(900).save(OUT / "logo.png")

icon = picture("draconic_world_emperor", 456, 256, 0.5, 0.5).crop((92, 0, 348, 256))
frame, mask = ImageDraw.Draw(icon), Image.new("L", (1024, 1024))
frame.rounded_rectangle((4, 4, 251, 251), 40, outline=(224, 179, 84), width=8)
ImageDraw.Draw(mask).rounded_rectangle((0, 0, 1023, 1023), 176, 255)
icon.putalpha(mask.resize((256, 256), Image.LANCZOS))
icon.save(OUT / "icon.png")
