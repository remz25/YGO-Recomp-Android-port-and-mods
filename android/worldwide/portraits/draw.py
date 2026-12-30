#!/usr/bin/env python3
"""Makes the portraits of the Nameless Duelist (160x96, 127 colours at most, magenta = nothing there) from three large pictures of the same pose on magenta.
usage: draw.py calm.png grin.png angry.png        (the build needs only the results: rival_1.png to rival_3.png)
       draw.py --seven dark.png earth.png light.png water.png wind.png fire.png leader.png        the duelists of the elements: seven_<name>.png"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 160, 96
LEFT, TOP, SCALE = 124, 0, 6.9                                     # the part of the picture that is shown: from the chest up, as everybody in this game
SKIN = (244, 172, 118)


def one_card(im):                                                   # instead of the fan: a hand that holds one card. The card itself is the game's own: ../portraits.py puts it there
    hand = [(203, 662), (235, 622), (280, 589), (330, 580), (374, 598), (374, 613), (350, 624), (391, 648), (388, 664), (352, 666), (369, 690), (369, 722), (347, 755), (334, 762), (332, 812), (265, 842), (230, 772), (208, 700)]
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(hand, 255); size = 1.22
    flip = lambda i, how: i.transform(im.size, Image.AFFINE, (-1 / size, 0, 365 + 348 / size, 0, 1 / size, 627 - 560 / size), how)       # turned round, so that the arm comes from the shoulder
    fist, m = flip(im, Image.BICUBIC), flip(m, Image.BILINEAR).point(lambda v: 255 * (v > 127))
    out = im.copy(); ImageDraw.Draw(out).polygon([(0, 420), (505, 420), (505, 540), (478, 556), (463, 590), (445, 660), (430, 720), (0, 720)], (255, 0, 255))
    out.paste(fist, (0, 0), m); return out


def tune(a, gone):                                                  # colours: fuller, warmer skin, clear steps, as on the game's own portraits
    a = a.astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    skin = (r > 170) & (g > 110) & (r - b > 60) & (g < r) & (r - g < 75)
    grey = a.mean(2, keepdims=True); a = grey + (a - grey) * 1.28
    a[skin] = a[skin] * .2 + np.array(SKIN) * .8 * (grey[skin] / 188)
    navy = (b > r + 15) & (b > g + 8); a[navy] = a[navy] * (1.05, 1.12, 1.4)
    a = (a - 128) * 1.14 + 134
    a[gone] = 0
    return a.clip(0, 255)


def portrait(body, head):
    im = Image.open(body).convert("RGB")
    if head != body:
        o = Image.open(head).convert("RGB"); m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m)
        d.polygon([(420, 0), (1130, 0), (1130, 440), (850, 440), (812, 475), (745, 502), (688, 470), (640, 440), (420, 440)], 255); im.paste(o, (0, 0), m)
        if "3" in os.path.basename(HEADS.get(head, "")):            # grey eyes on this one: brown as on the others
            a = np.asarray(im).astype(int).copy()
            for x0, y0, x1, y1 in ((655, 342, 710, 376), (788, 342, 838, 374)):
                p = a[y0:y1, x0:x1]; dark = (p.max(2) < 150) & (p.max(2) - p.min(2) < 45) & (p.max(2) > 45); p[dark] = p[dark] * (1.25, .85, .7)
            im = Image.fromarray(a.clip(0, 255).astype("uint8"))
    return finish(one_card(im), LEFT, TOP, SCALE, tune)


def element(path):                                                  # one of the seven duelists: their picture as it is, only smaller
    return finish(Image.open(path).convert("RGB"), 768 - W * 7.1 / 2, 4, 7.1, lambda a, gone: ((a.astype(float) - 128) * 1.08 + 134).clip(0, 255) * ~gone[..., None])


def finish(im, LEFT, TOP, SCALE, tune):
    a = np.asarray(im).astype(int)
    gone = (a[..., 0] > 150) & (a[..., 2] > 150) & (a[..., 1] < 90)
    keep = Image.fromarray((~gone * 255).astype("uint8")).filter(ImageFilter.MinFilter(5))
    rgb = Image.fromarray(np.where(np.asarray(keep)[..., None] > 0, tune(a, gone), 0).astype("uint8"))
    box = (LEFT, TOP, LEFT + W * SCALE, TOP + H * SCALE); small = lambda i, how: i.resize((W, H), how, box=box)
    m = np.asarray(small(keep, Image.BOX)) / 255; c = np.asarray(small(rgb, Image.BOX)).astype(float) / np.maximum(m, .05)[..., None]
    dark = np.asarray(small(rgb.convert("L").filter(ImageFilter.MinFilter(7)), Image.BOX)).astype(float); light = c.mean(2)
    line = ((light - dark) / 90).clip(0, .55); c *= (1 - line * .55)[..., None]                          # outlines would vanish between the pixels
    c = np.asarray(Image.fromarray(c.clip(0, 255).astype("uint8")).filter(ImageFilter.UnsharpMask(1, 90, 0))).astype(float)
    solid = m > .45; edge = solid & ~(np.roll(solid, 1, 0) & np.roll(solid, -1, 0) & np.roll(solid, 1, 1) & np.roll(solid, -1, 1)); edge[-1] = edge[0] = False
    c[edge] = c[edge] * .25
    q = Image.fromarray(c.clip(0, 255).astype("uint8")).quantize(100, Image.MEDIANCUT, dither=0).convert("RGB"); out = np.asarray(q).copy() & 0xF8
    out[~solid] = (248, 0, 248)
    return Image.fromarray(out)


HEADS = {}
if __name__ == "__main__":
    if sys.argv[1:2] == ["--seven"]:
        for f, n in zip(sys.argv[2:], ("dark", "earth", "light", "water", "wind", "fire", "leader")): element(f).save(os.path.join(HERE, f"seven_{n}.png"))
        sys.exit()
    for i, f in enumerate(sys.argv[1:4]): HEADS[f] = f"rival_{i + 1}.png"
    for f, n in HEADS.items(): portrait(sys.argv[1], f).save(os.path.join(HERE, n))
