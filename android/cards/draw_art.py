#!/usr/bin/env python3
"""Draws the original art for the starter set (72x80 PNGs in art/)."""
import math, pathlib, random
from PIL import Image, ImageChops, ImageDraw, ImageFilter

S, W, H = 8, 72 * 8, 80 * 8
OUT = pathlib.Path(__file__).resolve().parent / "art"


def radial(cx, cy, r, inner, outer):
    im = Image.new("RGB", (72, 80)); px = im.load()
    for y in range(80):
        for x in range(72):
            t = min(1, math.hypot(x - cx, y - cy) / r) ** .8
            px[x, y] = tuple(int(a + (b - a) * t) for a, b in zip(inner, outer))
    return im.resize((W, H), Image.BICUBIC)


def P(points):
    return [(x * S, y * S) for x, y in points]


def smooth(points, n=10):
    out, k = [], len(points)
    for i in range(k):
        a, b, c, d = (points[(i + j) % k] for j in (-1, 0, 1, 2))
        for s in range(n):
            t = s / n
            out.append(tuple(.5 * (2 * b[m] + (c[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * c[m] - d[m]) * t * t
                                   + (3 * b[m] - a[m] - 3 * c[m] + d[m]) * t ** 3) for m in (0, 1)))
    return out


def shape(im, points, top, bottom, edge=(20, 12, 20), light=(255, 255, 255), curve=True, line=5, shine=70):
    """A filled shape with a vertical gradient, soft upper-left light, lower-right shade and an outline."""
    pts = P(smooth(points) if curve else points)
    mask = Image.new("L", (W, H)); ImageDraw.Draw(mask).polygon(pts, fill=255)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    grad = Image.new("RGB", (1, H))
    for y in range(H):
        t = max(0, min(1, (y - y0) / max(1, y1 - y0)))
        grad.putpixel((0, y), tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    im.paste(grad.resize((W, H)), (0, 0), mask)
    soft = mask.filter(ImageFilter.GaussianBlur(14))
    lit = ImageChops.multiply(mask, ImageChops.subtract(mask, ImageChops.offset(soft, 16, 16)))
    dark = ImageChops.multiply(mask, ImageChops.subtract(mask, ImageChops.offset(soft, -16, -16)))
    im.paste(Image.new("RGB", (W, H), light), (0, 0), lit.point(lambda v: v * shine // 100))
    im.paste(Image.new("RGB", (W, H), edge), (0, 0), dark.point(lambda v: v * 65 // 100))
    if line:
        ImageDraw.Draw(im).line(pts + pts[:2], fill=edge, width=line, joint="curve")


def glow(im, draw, colour, blur=18, power=1.0):
    layer = Image.new("RGB", (W, H)); draw(ImageDraw.Draw(layer), colour)
    b = layer.filter(ImageFilter.GaussianBlur(blur))
    if power != 1: b = b.point(lambda v: min(255, int(v * power)))
    return ImageChops.add(im, b)


def dot(d, x, y, r, c):
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=c)


def eye(im, x, y, r, iris):
    im = glow(im, lambda d, c: dot(d, x, y, r * 1.5, c), iris, 10)
    d = ImageDraw.Draw(im)
    dot(d, x, y, r, (15, 10, 15)); dot(d, x, y, r * .8, iris)
    dot(d, x, y, r * .38, (10, 5, 10)); dot(d, x - r * .3, y - r * .35, r * .22, (255, 255, 255))
    return im


def mirror(points, cx=36):
    return [(2 * cx - x, y) for x, y in points]


def save(im, name):
    if (OUT / name).exists():       # the Sovereigns have newer, generated art; delete a file to have it drawn again
        return print("kept", name)
    im = im.resize((72, 80), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1, 70, 0))
    im.save(OUT / name)


def flame(im, x, y, w, h, lean=0):
    for k, c in ((1, (200, 40, 10)), (.72, (250, 120, 20)), (.42, (255, 225, 110))):
        a, b = w * k, h * k
        shape(im, [(x - a / 2, y - b * .15), (x - a * .42, y - b * .5), (x - a * .1 + lean * .5, y - b * .62),
                   (x + lean, y - b), (x + a * .28 + lean * .3, y - b * .55), (x + a / 2, y - b * .2), (x, y + 1)],
              c, c, c, c, line=0, shine=0)
    return im


def fox():
    im = radial(38, 48, 55, (150, 50, 30), (22, 8, 30)); rnd = random.Random(4)
    for _ in range(45):
        x, y = rnd.uniform(0, 72), rnd.uniform(0, 74)
        im = im if rnd.random() < .6 else glow(im, lambda d, c: dot(d, x, y, .8, c), (255, 150, 40), 5, 1.6)
    im = glow(im, lambda d, c: d.ellipse(P([(32, 6), (74, 60)]), fill=c), (190, 70, 10), 50)
    for x, y, w, h, l in ((60, 60, 24, 46, 3), (52, 64, 22, 58, -2), (64, 68, 20, 34, 5)):
        im = flame(im, x, y, w, h, l)
    fur, low = (250, 130, 40), (170, 50, 20)
    shape(im, [(20, 80), (17, 62), (24, 50), (40, 50), (52, 60), (55, 82), (38, 88)], fur, low, (70, 15, 15), (255, 210, 120))
    shape(im, [(24, 80), (24, 66), (30, 57), (37, 66), (38, 80), (31, 86)], (255, 240, 210), (240, 190, 140), (160, 70, 30))
    for m in (lambda p: p, lambda p: mirror(p, 30)):
        shape(im, m([(13, 34), (9, 12), (27, 26)]), fur, low, (70, 15, 15), (255, 220, 140), curve=False)
        shape(im, m([(15, 31), (12, 18), (23, 27)]), (70, 20, 25), (130, 40, 40), (70, 15, 15), curve=False, line=0, shine=0)
    shape(im, [(30, 23), (42, 26), (51, 35), (46, 47), (36, 56), (30, 60), (24, 56), (14, 47), (9, 35), (18, 26)],
          (255, 150, 50), (215, 80, 25), (70, 15, 15), (255, 230, 140))
    for m in (lambda p: p, lambda p: mirror(p, 30)):
        shape(im, m([(10, 38), (18, 46), (28, 48), (29, 58), (22, 54), (14, 47)]), (255, 245, 220), (240, 200, 150), (200, 100, 40), line=0)
    d = ImageDraw.Draw(im)
    for x, s in ((21, 1), (39, -1)):
        d.polygon(P([(x - 5 * s, 38), (x, 35.5), (x + 5 * s, 42), (x, 42)]), fill=(40, 8, 10))
        d.polygon(P([(x - 3 * s, 38.5), (x, 37), (x + 3.4 * s, 41), (x, 41)]), fill=(255, 235, 90))
        d.ellipse(P([(x - .9, 37), (x + .9, 41.3)]), fill=(40, 8, 10))
    d.ellipse(P([(27, 53), (33, 57)]), fill=(35, 12, 18)); dot(d, 29, 54.2, .7, (190, 150, 150))
    im = flame(im, 30, 28, 9, 15)
    save(im, "ember_fox.png")


def jelly():
    im = radial(36, 28, 62, (20, 90, 140), (4, 8, 40)); rnd = random.Random(9)
    im = glow(im, lambda d, c: d.polygon(P([(24, -4), (48, -4), (66, 84), (4, 84)]), fill=c), (14, 44, 60), 50)
    im = glow(im, lambda d, c: d.ellipse(P([(10, 6), (62, 50)]), fill=c), (40, 110, 140), 60)
    for i, x in enumerate((15, 21, 28, 34, 39, 45, 52, 57)):
        path = [(x + math.sin(t / 5 + i * 1.3) * (1.5 + t / 14) + (x - 36) * t / 170, 38 + t) for t in range(0, 34 + (i * 7) % 12)]
        im = glow(im, lambda d, c: d.line(P(path), fill=c, width=12), (60, 60, 190), 9)
        ImageDraw.Draw(im).line(P(path), fill=(140, 200, 255) if i % 2 else (220, 150, 255), width=9, joint="curve")
    for i, x in enumerate((29, 36, 43)):
        for t in range(26):
            r = 3.2 - t * .1; dot(ImageDraw.Draw(im), x + math.sin(t / 3 + i * 2) * 2, 38 + t, r, (200 - t * 3, 130 + t, 230))
    shape(im, [(36, 6), (52, 11), (62, 27), (61, 40), (54, 37), (48, 42), (42, 38), (36, 43), (30, 38), (24, 42), (18, 37), (11, 40), (10, 27), (20, 11)],
          (150, 240, 255), (110, 70, 200), (25, 20, 90), (240, 255, 255), shine=90)
    im = glow(im, lambda d, c: dot(d, 36, 24, 8, c), (255, 210, 90), 26)
    d = ImageDraw.Draw(im); dot(d, 36, 24, 5.5, (255, 215, 110)); dot(d, 35, 23, 3.2, (255, 250, 220))
    for x, y, r in ((20, 26, 1.8), (25, 15, 1.4), (47, 15, 1.4), (52, 26, 1.8), (24, 33, 1.3), (48, 33, 1.3)):
        im = glow(im, lambda d, c: dot(d, x, y, r, c), (190, 255, 240), 5, 1.4)
    for _ in range(22):
        x, y, r = rnd.uniform(2, 70), rnd.uniform(2, 78), rnd.uniform(.4, 1.3)
        ImageDraw.Draw(im).ellipse(P([(x - r, y - r), (x + r, y + r)]), outline=(130, 210, 240), width=4)
    save(im, "lantern_jelly.png")


def golem():
    im = radial(36, 18, 70, (190, 215, 130), (20, 50, 35)); rnd = random.Random(2)
    for x in (4, 13, 60, 69):
        shape(im, [(x - 3, 84), (x - 2, -4), (x + 2, -4), (x + 4, 84)], (60, 95, 60), (25, 45, 30), (20, 40, 28), curve=False, line=0)
    stone, low, edge, lt = (165, 160, 145), (85, 85, 85), (35, 38, 38), (235, 235, 205)
    for m in (lambda p: p, mirror):
        shape(im, m([(5, 44), (14, 40), (19, 50), (17, 66), (6, 66), (2, 56)]), stone, low, edge, lt)
        shape(im, m([(3, 64), (16, 62), (20, 72), (15, 81), (5, 80), (0, 72)]), stone, low, edge, lt)
        shape(im, m([(20, 68), (34, 68), (34, 84), (18, 84)]), stone, low, edge, lt, curve=False)
    shape(im, [(18, 36), (36, 32), (54, 36), (58, 52), (50, 70), (36, 73), (22, 70), (14, 52)], stone, low, edge, lt)
    for m in (lambda p: p, mirror):
        shape(im, m([(4, 40), (8, 28), (20, 26), (27, 36), (20, 46), (8, 47)]), stone, low, edge, lt)
    shape(im, [(24, 16), (36, 12), (48, 16), (51, 28), (45, 38), (36, 40), (27, 38), (21, 28)], (185, 180, 160), (110, 108, 100), edge, lt)
    d = ImageDraw.Draw(im)
    d.polygon(P([(23, 24), (49, 24), (46, 31), (37, 28.5), (35, 28.5), (26, 31)]), fill=(28, 30, 32))
    for x in (29.5, 42.5): im = glow(im, lambda d, c: dot(d, x, 27, 1.9, c), (150, 255, 120), 9, 1.5); dot(ImageDraw.Draw(im), x, 27, 1.4, (235, 255, 190))
    d = ImageDraw.Draw(im); d.line(P([(30, 35), (36, 34), (42, 35)]), fill=edge, width=7)
    im = glow(im, lambda d, c: d.polygon(P([(36, 45), (42, 52), (36, 60), (30, 52)]), fill=c), (70, 200, 80), 14)
    shape(im, [(36, 46), (41, 52), (36, 59), (31, 52)], (210, 255, 170), (60, 170, 80), (20, 60, 30), curve=False)
    for a, b in (((22, 50), (27, 57)), ((27, 57), (24, 63)), ((49, 46), (45, 51)), ((10, 52), (13, 59)), ((62, 50), (60, 58))):
        ImageDraw.Draw(im).line(P([a, b]), fill=(55, 58, 56), width=6)
    def moss(cx, cy, rx, ry, n):
        d = ImageDraw.Draw(im)
        for i in range(n):
            t, r = rnd.uniform(0, 6.28), rnd.random() ** .5
            x, y = cx + math.cos(t) * rx * r, cy + math.sin(t) * ry * r
            g = 105 + int(70 * (cy + ry - y) / (2 * ry)) + rnd.randint(-12, 25); dot(d, x, y, rnd.uniform(.9, 2), (g // 2, g, g // 4))
    moss(14, 29, 10, 4.5, 90); moss(58, 29, 10, 4.5, 90); moss(36, 14, 12, 3.5, 90); moss(8, 63, 6, 2, 30); moss(64, 63, 6, 2, 30)
    d = ImageDraw.Draw(im)
    for x, y in ((12, 27), (61, 26), (40, 11)):
        for k in range(5): dot(d, x + math.cos(k * 1.257) * 1.5, y + math.sin(k * 1.257) * 1.5, 1.1, (255, 225, 240))
        dot(d, x, y, 1, (255, 200, 60))
    d.line(P([(29, 12), (28, 5)]), fill=(70, 100, 40), width=8); shape(im, [(28, 6), (22, 5), (20, 1), (26, 1)], (150, 210, 80), (70, 140, 50), (30, 60, 25))
    shape(im, [(28, 6), (33, 5), (35, 0), (30, 1)], (150, 210, 80), (70, 140, 50), (30, 60, 25))
    save(im, "moss_golem.png")


def bolt(im, a, b, rnd, width=7, colour=(150, 190, 255)):
    pts = [a, b]
    for k in range(4):
        new = [pts[0]]
        for p, q in zip(pts, pts[1:]):
            j = math.hypot(q[0] - p[0], q[1] - p[1]) * .2
            new += [((p[0] + q[0]) / 2 + rnd.uniform(-j, j), (p[1] + q[1]) / 2 + rnd.uniform(-j, j)), q]
        pts = new
    im = glow(im, lambda d, c: d.line(P(pts), fill=c, width=width * 3), colour, 12, 1.4)
    ImageDraw.Draw(im).line(P(pts), fill=(250, 250, 255), width=width, joint="curve"); return im


def manta():
    im = radial(36, 40, 60, (95, 95, 150), (18, 16, 48)); rnd = random.Random(11)
    clouds = Image.new("RGB", (W, H)); d = ImageDraw.Draw(clouds)
    for _ in range(50):
        x, y = rnd.uniform(-5, 77), rnd.choice((rnd.uniform(-4, 14), rnd.uniform(64, 86))); dot(d, x, y, rnd.uniform(5, 10), rnd.choice(((60, 60, 95), (40, 38, 72), (80, 80, 120))))
    im = ImageChops.add(im, clouds.filter(ImageFilter.GaussianBlur(22)))
    for a, b in (((8, -2), (20, 30)), ((66, -2), (54, 28)), ((4, 82), (15, 50)), ((62, 82), (60, 48))): im = bolt(im, a, b, rnd)
    ImageDraw.Draw(im).line(P([(36 + math.sin(t / 6) * 5 * t / 26, 54 + t) for t in range(27)]), fill=(30, 60, 90), width=20, joint="curve")
    ImageDraw.Draw(im).line(P([(36 + math.sin(t / 6) * 5 * t / 26, 54 + t) for t in range(27)]), fill=(80, 190, 200), width=9, joint="curve")
    shape(im, [(36, 18), (43, 22), (52, 24), (64, 20), (72, 28), (66, 38), (55, 44), (45, 54), (36, 60), (27, 54), (17, 44), (6, 38), (0, 28), (8, 20), (20, 24), (29, 22)],
          (70, 210, 215), (25, 60, 130), (10, 15, 50), (225, 255, 255), shine=85)
    for m in (lambda p: p, mirror):
        shape(im, m([(31, 22), (25, 17), (25, 9), (29, 12), (34, 19)]), (90, 220, 220), (30, 100, 150), (10, 15, 50))
        pts = m([(31, 48), (24, 40), (16, 34), (6, 30)])
        im = glow(im, lambda d, c: d.line(P(pts), fill=c, width=12), (230, 210, 60), 8); ImageDraw.Draw(im).line(P(pts), fill=(255, 245, 150), width=7, joint="curve")
        pts = m([(33, 40), (26, 33), (18, 29)]); ImageDraw.Draw(im).line(P(pts), fill=(255, 235, 110), width=6, joint="curve")
    shape(im, [(36, 32), (40, 40), (36, 54), (32, 40)], (255, 250, 170), (235, 160, 40), (110, 70, 20))
    for x in (29, 43): im = eye(im, x, 25.5, 2.3, (255, 220, 60))
    save(im, "volt_manta.png")


def gear(d, cx, cy, r, n, c, hole):
    pts = []
    for i in range(n * 4):
        a = (i + .5) * math.pi / (2 * n); q = r if i % 4 < 2 else r * .8; pts.append((cx + math.cos(a) * q, cy + math.sin(a) * q))
    d.polygon(P(pts), fill=c); dot(d, cx, cy, r * .35, hole)


def owl():
    im = radial(36, 32, 60, (255, 235, 170), (95, 55, 60))
    for x, y, r, n in ((8, 14, 15, 12), (66, 10, 13, 10), (68, 62, 16, 12), (4, 64, 13, 10)): gear(ImageDraw.Draw(im), x, y, r, n, (170, 120, 85), (205, 160, 115))
    im = im.filter(ImageFilter.GaussianBlur(6)); brass, low, edge, lt = (235, 180, 75), (140, 80, 35), (60, 28, 18), (255, 250, 200)
    for m in (lambda p: p, mirror):
        for k in range(4):
            shape(im, m([(19, 36 + k * 4), (8 - k, 44 + k * 5), (5 + k * 2, 62 + k * 5), (12 + k * 3, 60 + k * 4), (21, 48 + k * 4)]), (205 - k * 12, 140 - k * 8, 60), (115, 62, 30), edge, lt)
    shape(im, [(36, 28), (52, 36), (54, 56), (46, 72), (36, 76), (26, 72), (18, 56), (20, 36)], brass, low, edge, lt)
    d = ImageDraw.Draw(im); dot(d, 36, 55, 11.5, edge); dot(d, 36, 55, 10.3, (45, 40, 60))
    gear(d, 32.5, 52, 6.2, 9, (240, 200, 105), (70, 40, 30)); gear(d, 40.5, 58.5, 5, 8, (205, 125, 75), (60, 30, 25)); dot(d, 40, 50, 1.7, (230, 60, 60)); dot(d, 39.5, 49.5, .6, (255, 200, 200))
    for m in (lambda p: p, mirror):
        shape(im, m([(16, 20), (12, 3), (30, 12)]), brass, low, edge, lt, curve=False)
        shape(im, m([(26, 73), (32, 73), (33, 79), (24, 79)]), (215, 215, 220), (110, 110, 125), edge, curve=False)
    shape(im, [(36, 9), (50, 12), (57, 24), (52, 36), (36, 41), (20, 36), (15, 24), (22, 12)], (250, 200, 95), (175, 105, 45), edge, lt)
    for x in (26.5, 45.5):
        d = ImageDraw.Draw(im); dot(d, x, 23.5, 9, edge); dot(d, x, 23.5, 7.9, (225, 225, 230)); dot(d, x, 23.5, 6.7, (30, 60, 80))
        im = glow(im, lambda d, c: dot(d, x, 23.5, 5, c), (60, 210, 230), 12, 1.2); d = ImageDraw.Draw(im); dot(d, x, 23.5, 4.8, (130, 245, 250))
        d.line(P([(x, 23.5), (x, 19.4)]), fill=(20, 30, 50), width=8); d.line(P([(x, 23.5), (x + 2.8, 25)]), fill=(20, 30, 50), width=8); dot(d, x - 2.5, 20.5, 1, (255, 255, 255))
    shape(im, [(32.5, 27), (39.5, 27), (36, 37)], (240, 240, 235), (140, 130, 130), edge, curve=False)
    d = ImageDraw.Draw(im)
    for x, y in ((21, 40), (51, 40), (22, 66), (50, 66), (36, 12.5)): dot(d, x, y, 1.2, edge); dot(d, x - .2, y - .2, .8, (255, 240, 180))
    save(im, "clockwork_owl.png")


def serpent():
    im = radial(40, 42, 60, (110, 40, 150), (10, 4, 28)); rnd = random.Random(7)
    for _ in range(90): dot(ImageDraw.Draw(im), rnd.uniform(0, 72), rnd.uniform(0, 80), rnd.uniform(.15, .55), rnd.choice(((255, 255, 255), (200, 170, 255), (255, 200, 230))))
    im = glow(im, lambda d, c: d.ellipse(P([(22, 32), (62, 72)]), fill=c), (190, 60, 170), 40)
    dot(ImageDraw.Draw(im), 42, 52, 13, (4, 0, 10))
    im = glow(im, lambda d, c: d.ellipse(P([(28.5, 38.5), (55.5, 65.5)]), outline=c, width=14), (255, 150, 230), 8, 1.3)
    spine = []
    for t in range(150):
        a = 2.0 + t / 150 * 6.9; r = 27 - t * .035
        spine.append((42 + math.cos(a) * r * (1 if t < 110 else 1 + (t - 110) * .004), 52 + math.sin(a) * r * .88 - max(0, t - 105) * .0))
    neck = spine[:118]; tail_to_head = [(p, 1.5 + min(6.8, i * .085)) for i, p in enumerate(neck)]
    x, y = neck[-1]
    for i in range(34):
        q = i / 34; tail_to_head.append(((x + (20 - x) * q - math.sin(q * 3.1) * 7, y + (22 - y) * q), 8.2 - q * 1.6))
    d = ImageDraw.Draw(im)
    for i, ((px, py), r) in enumerate(tail_to_head):
        if i % 7 == 0 and i > 12:
            ax, ay = tail_to_head[i - 3][0]; dx, dy = px - ax, py - ay; n = math.hypot(dx, dy) or 1
            ox, oy = dy / n, -dx / n
            d.polygon(P([(px - dx, py - dy), (px + ox * (r + 4.5) - dx * 1.4, py + oy * (r + 4.5) - dy * 1.4), (px + dx, py + dy)]), fill=(230, 90, 190), outline=(40, 5, 50))
    for (px, py), r in tail_to_head: dot(d, px, py, r + .7, (14, 4, 32))
    for k, c in ((1, (52, 30, 105)), (.78, (82, 50, 155)), (.5, (122, 82, 205)), (.22, (172, 135, 240))):
        for (px, py), r in tail_to_head: dot(d, px - (1 - k) * r * .35, py - (1 - k) * r * .45, r * k, c)
    for i, ((px, py), r) in enumerate(tail_to_head):
        if i % 4 == 0 and r > 3: d.arc(P([(px - r * .8, py - r * .8), (px + r * .8, py + r * .8)]), 20, 150, fill=(45, 22, 92), width=5)
        if rnd.random() < .3 and r > 3: dot(d, px + rnd.uniform(-.6, .6) * r, py + rnd.uniform(-.6, .6) * r, rnd.uniform(.3, .75), (255, 240, 255))
    edge = (16, 4, 34)
    for o in (0, 5): shape(im, [(27 + o, 14 + o * .4), (38 + o, 6 + o), (50 + o * .6, 5 + o * 1.8), (40 + o, 12 + o), (31 + o, 20 + o * .3)], (250, 215, 245), (165, 75, 160), edge)
    shape(im, [(7, 34), (16, 33), (26, 31), (28, 36), (18, 39), (9, 39)], (105, 70, 175), (55, 30, 105), edge)
    d = ImageDraw.Draw(im); d.polygon(P([(5, 30), (25, 27), (25, 34), (8, 36)]), fill=(150, 20, 80))
    shape(im, [(2, 26), (9, 20), (17, 13), (28, 11), (35, 18), (33, 28), (26, 32), (17, 30), (5, 31)], (155, 115, 230), (75, 42, 145), edge, (235, 215, 255), shine=80)
    d = ImageDraw.Draw(im)
    for x in (6, 10.5, 15): d.polygon(P([(x - 1.3, 30), (x + 1.3, 30), (x - .2, 34)]), fill=(255, 250, 240))
    for x in (12, 17): d.polygon(P([(x - 1, 37), (x + 1, 37), (x, 33.8)]), fill=(255, 250, 240))
    dot(d, 5, 25, .8, edge); d.line(P([(14, 17), (24, 18.5)]), fill=edge, width=9)
    im = glow(im, lambda d, c: d.polygon(P([(15, 19), (24, 20), (21, 23.5), (17, 23)]), fill=c), (255, 90, 120), 10, 1.4)
    d = ImageDraw.Draw(im); d.polygon(P([(15, 19), (24, 20), (21, 23.5), (17, 23)]), fill=(255, 235, 120)); d.ellipse(P([(18.7, 19.3), (20.3, 23.5)]), fill=(60, 0, 30))
    save(im, "void_serpent.png")


def suppressor():
    im = radial(36, 34, 62, (70, 40, 130), (8, 4, 24)); rnd = random.Random(5)
    d = ImageDraw.Draw(im)
    for r, w in ((31, 9), (27, 4)): d.ellipse(P([(36 - r, 32 - r), (36 + r, 32 + r)]), outline=(150, 70, 210), width=w)
    for k in range(3):                                             # seal behind the caster
        a = [math.radians(-90 + 120 * j + 40 * k) for j in range(3)]
        d.line(P([(36 + math.cos(t) * 27, 32 + math.sin(t) * 27) for t in a + a[:1]]), fill=(115, 55, 180), width=5)
    im = glow(im, lambda d, c: d.ellipse(P([(5, 1), (67, 63)]), outline=c, width=16), (150, 60, 220), 14, 1.2)
    edge = (14, 6, 28)
    shape(im, [(36, 22), (48, 30), (56, 48), (64, 84), (8, 84), (16, 48), (24, 30)], (72, 46, 120), (22, 12, 48), edge, (190, 160, 255))
    for m in (lambda p: p, mirror):
        shape(im, m([(36, 42), (30, 60), (24, 84), (36, 84)]), (48, 28, 88), (16, 8, 34), edge, line=0)
        shape(im, m([(24, 32), (12, 36), (4, 50), (10, 58), (20, 50), (28, 42)]), (92, 58, 150), (36, 20, 72), edge, (200, 170, 255))
        shape(im, m([(5, 48), (9, 44), (13, 50), (11, 57), (6, 57)]), (225, 200, 215), (150, 110, 150), edge)
        shape(im, m([(23, 29), (33, 34), (36, 41), (28, 40)]), (225, 185, 90), (135, 85, 35), edge, curve=False)
    shape(im, [(36, 3), (45, 12), (50, 26), (44, 37), (36, 41), (28, 37), (22, 26), (27, 12)], (105, 68, 170), (40, 22, 80), edge, (220, 195, 255))
    shape(im, [(36, 13), (43, 20), (44, 29), (36, 37), (28, 29), (29, 20)], (16, 8, 30), (6, 2, 14), edge, line=0, shine=0)
    for x, s in ((32, 1), (40, -1)):
        im = glow(im, lambda d, c: d.polygon(P([(x - 2.8 * s, 23), (x + 2.6 * s, 25.5), (x - 1.5 * s, 27)]), fill=c), (255, 60, 120), 9, 1.7)
        ImageDraw.Draw(im).polygon(P([(x - 2.8 * s, 23), (x + 2.6 * s, 25.5), (x - 1.5 * s, 27)]), fill=(255, 215, 225))
    shape(im, [(36, 8), (38.5, 12), (36, 17), (33.5, 12)], (255, 150, 190), (190, 30, 90), (70, 5, 40), curve=False)
    im = glow(im, lambda d, c: d.rectangle(P([(27, 46), (45, 72)]), fill=c), (40, 170, 140), 24)
    shape(im, [(28, 46), (44, 46), (44, 71), (28, 71)], (70, 190, 160), (20, 95, 90), (8, 40, 40), curve=False)   # a sealed spell
    d = ImageDraw.Draw(im); d.rectangle(P([(30.5, 49), (41.5, 60)]), outline=(190, 250, 230), width=5)
    for y in (63.5, 66.5): d.line(P([(30.5, y), (41.5, y)]), fill=(170, 235, 215), width=4)
    for a, b in (((24, 44), (48, 73)), ((48, 44), (24, 73))):      # chained shut
        n = 9
        for k in range(n + 1):
            x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
            ImageDraw.Draw(im).ellipse(P([(x - 2, y - 2), (x + 2, y + 2)]), outline=edge, width=13)
            ImageDraw.Draw(im).ellipse(P([(x - 1.8, y - 1.8), (x + 1.8, y + 1.8)]), outline=(235, 215, 235) if k % 2 else (175, 150, 185), width=7)
    im = glow(im, lambda d, c: dot(d, 36, 58.5, 4, c), (255, 60, 120), 12, 1.4)
    d = ImageDraw.Draw(im); dot(d, 36, 58.5, 4, edge); dot(d, 36, 58.5, 3.2, (230, 50, 110)); dot(d, 35, 57.4, 1, (255, 215, 230))
    for _ in range(26):
        x, y = rnd.uniform(1, 71), rnd.uniform(1, 78); dot(ImageDraw.Draw(im), x, y, rnd.uniform(.2, .6), (225, 170, 255))
    save(im, "arcane_suppression.png")


def avenger():
    im = radial(34, 30, 62, (235, 110, 35), (45, 6, 16)); rnd = random.Random(8)
    for x, y, w, h, l in ((6, 84, 30, 58, 4), (22, 84, 26, 44, -3), (52, 84, 30, 52, 3), (68, 84, 26, 66, -4)): im = flame(im, x, y, w, h, l)
    im = im.filter(ImageFilter.GaussianBlur(9)); edge = (38, 6, 14)
    shape(im, [(30, 28), (16, 34), (4, 52), (0, 82), (30, 84), (40, 50)], (150, 16, 30), (60, 4, 18), edge, (255, 120, 90))       # cape
    red, low, lt, gold, dgold = (225, 45, 40), (95, 10, 25), (255, 190, 160), (250, 205, 100), (165, 95, 35)
    shape(im, [(24, 62), (36, 60), (37, 84), (20, 84)], red, low, edge, lt, curve=False); shape(im, [(38, 60), (49, 62), (54, 84), (39, 84)], red, low, edge, lt, curve=False)
    shape(im, [(23, 34), (36, 30), (50, 34), (50, 48), (45, 60), (37, 64), (28, 60), (22, 48)], red, low, edge, lt)
    shape(im, [(36, 37), (42, 43), (36, 54), (31, 43)], gold, dgold, edge, curve=False)
    shape(im, [(24, 58), (49, 58), (52, 70), (37, 65), (21, 70)], gold, dgold, edge, curve=False)
    shape(im, [(20, 38), (27, 42), (24, 56), (18, 64), (12, 60), (15, 48)], red, low, edge, lt)
    for m in (lambda p: p, lambda p: mirror(p, 36.5)):
        shape(im, m([(28, 30), (18, 28), (10, 35), (12, 44), (22, 43), (29, 38)]), (240, 60, 45), low, edge, lt)
        shape(im, m([(16, 30), (7, 23), (11, 35)]), gold, dgold, edge, curve=False)
    shape(im, [(48, 40), (55, 39), (61, 45), (58, 51), (51, 49)], red, low, edge, lt)
    im = glow(im, lambda d, c: d.line(P([(58, 46), (67, 2)]), fill=c, width=60), (255, 120, 20), 26, 1.3)                         # burning sword
    for x, y, h in ((60, 38, 14), (62.5, 27, 15), (65, 16, 14)): im = flame(im, x, y, 11, h, 3)
    shape(im, [(56.5, 41), (62, 2), (67, -4), (68, 3), (61.5, 42)], (255, 250, 215), (255, 190, 90), (120, 30, 10), curve=False)
    shape(im, [(52, 40), (66, 43), (65, 46.5), (51, 43.5)], gold, dgold, edge, curve=False)
    ImageDraw.Draw(im).line(P([(58.5, 44), (56, 55)]), fill=edge, width=26); ImageDraw.Draw(im).line(P([(58.3, 45), (56.2, 54)]), fill=(120, 60, 35), width=14)
    shape(im, [(54, 45), (61, 46), (60, 52), (53, 51)], (240, 60, 45), low, edge, lt)
    im = flame(im, 34, 14, 16, 18, -7)                                                                                            # plume
    shape(im, [(36, 8), (45, 12), (47, 23), (43, 33), (36.5, 37), (30, 33), (26, 23), (28, 12)], (240, 60, 45), low, edge, lt)
    shape(im, [(28, 19), (36.5, 22.5), (45, 19), (44, 26), (36.5, 27.5), (29, 26)], (25, 5, 12), (15, 2, 8), edge, curve=False, line=0, shine=0)
    shape(im, [(34.8, 7), (38.2, 7), (37.6, 24), (36.5, 27), (35.4, 24)], gold, dgold, edge, curve=False)
    for x, s in ((32.2, 1), (40.8, -1)):
        im = glow(im, lambda d, c: d.polygon(P([(x - 2.6 * s, 22), (x + 2 * s, 23.8), (x - 1.5 * s, 25)]), fill=c), (255, 190, 40), 8, 1.7)
        ImageDraw.Draw(im).polygon(P([(x - 2.6 * s, 22), (x + 2 * s, 23.8), (x - 1.5 * s, 25)]), fill=(255, 250, 200))
    d = ImageDraw.Draw(im)
    for x in (33, 36.5, 40): d.line(P([(x, 29.5), (x, 34)]), fill=edge, width=5)
    for _ in range(40): dot(d, rnd.uniform(0, 72), rnd.uniform(0, 80), rnd.uniform(.25, .8), rnd.choice(((255, 220, 120), (255, 160, 50))))
    save(im, "crimson_avenger.png")


def collector():
    im = radial(36, 30, 60, (20, 110, 120), (3, 8, 26)); rnd = random.Random(11); edge = (4, 8, 20)
    for x, h in ((4, 26), (13, 17), (60, 19), (69, 28)):                                         # gravestones
        shape(im, [(x - 6, 84), (x - 6, 84 - h), (x - 3, 80 - h), (x + 3, 80 - h), (x + 6, 84 - h), (x + 6, 84)], (52, 78, 96), (16, 28, 46), edge, (120, 170, 180))
    robe, rlow, rlt = (58, 40, 92), (14, 10, 34), (130, 160, 215)
    shape(im, [(36, 16), (50, 26), (58, 48), (66, 86), (6, 86), (14, 48), (22, 26)], robe, rlow, edge, rlt)
    for x in (19, 28, 44, 53): shape(im, [(x, 54), (x + 3, 86), (x - 3, 86)], (24, 16, 48), (10, 6, 24), edge, line=0, shine=0)
    bone, blow, blt = (196, 214, 190), (92, 112, 118), (245, 255, 235)
    for m in (lambda p: p, mirror):
        shape(im, m([(28, 13), (22, 9), (17, 1), (15, -4), (13, 6), (17, 15), (25, 20)]), bone, blow, edge, blt)      # horns
        shape(im, m([(23, 28), (10, 33), (5, 47), (11, 60), (20, 58), (27, 40)]), robe, rlow, edge, rlt)              # sleeves
    shape(im, [(36, 5), (46, 12), (50, 26), (44, 36), (36, 40), (28, 36), (22, 26), (26, 12)], (74, 52, 116), (22, 14, 48), edge, rlt)
    shape(im, [(36, 11), (43, 16), (44, 25), (40, 30), (39.5, 36), (32.5, 36), (32, 30), (28, 25), (29, 16)], bone, blow, edge, blt)
    for s in (1, -1):
        c = 36 - 4.2 * s
        shape(im, [(c - 2.8, 21), (c + 2.4, 20.5), (c + 2.6, 25), (c - 1.8, 25.5)], (6, 8, 20), (2, 2, 8), edge, line=0, shine=0)
        im = glow(im, lambda d, k: dot(d, c, 23.2, 1.5, k), (60, 255, 200), 9, 1.8); dot(ImageDraw.Draw(im), c, 23.2, .9, (225, 255, 240))
    d = ImageDraw.Draw(im); d.polygon(P([(36, 25.5), (37.3, 28.5), (34.7, 28.5)]), fill=edge)
    for x in (34, 36, 38): d.line(P([(x, 31), (x, 35.5)]), fill=edge, width=4)
    im = glow(im, lambda d, k: d.ellipse(P([(25, 48), (47, 70)]), fill=k), (40, 225, 185), 26, 1.3)                    # jar of souls
    shape(im, [(29, 47), (43, 47), (48, 56), (46, 68), (40, 73), (32, 73), (26, 68), (24, 56)], (45, 160, 150), (10, 60, 82), edge, (205, 255, 240))
    for x, y, r in ((32, 63, 3.4), (40.5, 59, 3), (37, 67, 2.6)):
        im = glow(im, lambda d, k: dot(d, x, y, r, k), (120, 255, 210), 8, 1.2); d = ImageDraw.Draw(im); dot(d, x, y, r * .8, (225, 255, 240))
        for q in (-1, 1): dot(d, x + q * r * .3, y - r * .1, r * .17, (10, 60, 70))
    shape(im, [(28, 44), (44, 44), (43, 48.5), (29, 48.5)], (190, 155, 90), (90, 62, 40), edge, curve=False)
    for m in (lambda p: p, mirror):
        for k in range(4): shape(im, m([(16, 54 + 3.6 * k), (25, 54 + 3.4 * k), (29, 56.5 + 3 * k), (25, 57.5 + 3.2 * k), (16, 57.6 + 3.4 * k)]), bone, blow, edge, blt)
    for x, y, h, l in ((9, 24, 22, 4), (63, 18, 24, -5), (56, 5, 14, 3)):                                             # souls coming in
        im = glow(im, lambda d, k: d.polygon(P([(x - 3, y), (x + 3, y), (x + l, y - h * .75)]), fill=k), (70, 240, 200), 14, 1.1)
        shape(im, [(x - 3, y - 1), (x, y + 3), (x + 3, y - 1), (x + 2 + l * .4, y - h * .35), (x + l, y - h * .75), (x - 1 + l * .3, y - h * .3)], (150, 250, 220), (40, 150, 150), (12, 70, 80), line=5)
        d = ImageDraw.Draw(im); dot(d, x - 1.1, y, .6, edge); dot(d, x + 1.1, y, .6, edge)
    for _ in range(26): dot(ImageDraw.Draw(im), rnd.uniform(0, 72), rnd.uniform(0, 80), rnd.uniform(.2, .55), (150, 255, 220))
    save(im, "abyssal_collector.png")


def guardian():
    im = radial(36, 26, 58, (255, 232, 160), (40, 44, 104)); edge = (46, 34, 60)
    im = glow(im, lambda d, k: [d.polygon(P([(36, 24), (36 + 70 * math.cos(a - .05), 24 + 70 * math.sin(a - .05)), (36 + 70 * math.cos(a + .05), 24 + 70 * math.sin(a + .05))]), fill=k)
                                for a in (math.pi * n / 7 for n in range(14))], (255, 226, 150), 14, .55)                 # rays
    white, wlow, wlt = (250, 248, 255), (140, 150, 205), (255, 255, 255)
    for m in (lambda p: p, mirror):
        for k in range(5): shape(im, m([(30, 34 + 3 * k), (18, 22 + 7 * k), (3 + k, 3 + 13 * k), (1 + 2 * k, 12 + 13 * k), (12, 33 + 7 * k), (28, 42 + 3 * k)]), white, wlow, edge, wlt)  # wings
    gold, glow_, glt = (244, 200, 92), (140, 88, 34), (255, 246, 196)
    shape(im, [(30, 34), (42, 34), (46, 52), (54, 86), (18, 86), (26, 52)], (238, 240, 252), (118, 128, 184), edge, wlt)
    for x in (27, 45): shape(im, [(36 + (x - 36) * .4, 52), (x + 2, 86), (x - 2, 86)], (170, 178, 222), (96, 104, 160), edge, line=0, shine=0)
    shape(im, [(27, 32), (36, 36), (45, 32), (46, 44), (36, 54), (26, 44)], gold, glow_, edge, glt)                       # breastplate
    for m in (lambda p: p, mirror): shape(im, m([(28, 30), (20, 32), (18, 39), (24, 42), (29, 38)]), gold, glow_, edge, glt)
    shape(im, [(36, 8), (45, 13), (47, 26), (45, 35), (27, 35), (25, 26), (27, 13)], (250, 214, 120), (168, 106, 48), edge, glt)  # hair
    shape(im, [(36, 13), (41.5, 17), (41.5, 25), (36, 31), (30.5, 25), (30.5, 17)], (255, 232, 214), (222, 170, 156), edge, wlt)
    d = ImageDraw.Draw(im)
    for x in (33.2, 38.8): d.ellipse(P([(x - 1.2, 21), (x + 1.2, 23.4)]), fill=(48, 84, 170)); dot(d, x - .3, 21.7, .4, (255, 255, 255))
    d.line(P([(34.8, 27.4), (37.2, 27.4)]), fill=(150, 80, 84), width=4)
    shape(im, [(29, 16), (36, 11), (43, 16), (42, 18.5), (36, 14.5), (30, 18.5)], gold, glow_, edge, glt, curve=False)
    im = glow(im, lambda d, k: d.ellipse(P([(24, 1), (48, 8)]), outline=k, width=16), (255, 236, 150), 10, 1.3)           # halo
    ImageDraw.Draw(im).ellipse(P([(24, 1), (48, 8)]), outline=(255, 250, 214), width=9)
    shape(im, [(36, 44), (50, 48), (49, 64), (36, 77), (23, 64), (22, 48)], gold, glow_, edge, glt)                       # shield
    shape(im, [(36, 48), (46, 51), (45, 62), (36, 72), (27, 62), (26, 51)], (120, 170, 240), (40, 60, 150), edge, wlt)
    im = glow(im, lambda d, k: dot(d, 36, 59, 5, k), (255, 244, 180), 22, 1.7)                                            # the last light
    ImageDraw.Draw(im).polygon(P([(36 + (8 if n % 4 == 0 else 5 if n % 2 == 0 else 1.7) * math.sin(math.pi * n / 8), 59 - (8 if n % 4 == 0 else 5 if n % 2 == 0 else 1.7) * math.cos(math.pi * n / 8)) for n in range(16)]), fill=(255, 253, 232))
    for m in (lambda p: p, mirror): shape(im, m([(19, 40), (25, 42), (26, 52), (30, 56), (27, 60), (20, 54)]), (255, 232, 214), (214, 160, 150), edge, wlt)
    rnd = random.Random(5)
    for _ in range(24): dot(ImageDraw.Draw(im), rnd.uniform(0, 72), rnd.uniform(0, 80), rnd.uniform(.2, .6), (255, 250, 210))
    save(im, "guardian_of_the_last_light.png")


def emperor():
    im = radial(36, 24, 64, (255, 170, 60), (70, 6, 14)); rnd = random.Random(21); edge = (40, 6, 12)
    im = glow(im, lambda d, c: [d.polygon(P([(36, 22), (36 + 90 * math.cos(a), 22 + 90 * math.sin(a)), (36 + 90 * math.cos(a + .1), 22 + 90 * math.sin(a + .1))]), fill=c)
                                for a in [k * .449 for k in range(14)]], (150, 60, 10), 6)                                         # sun rays
    for x, y, w, h, l in ((4, 84, 30, 74, 5), (68, 84, 30, 74, -5), (18, 84, 24, 50, -4), (54, 84, 24, 50, 4)): im = flame(im, x, y, w, h, l)
    im = im.filter(ImageFilter.GaussianBlur(7))
    red, low, lt, gold, dgold = (205, 30, 35), (75, 6, 22), (255, 170, 140), (255, 215, 110), (170, 95, 30)
    for m in (lambda p: p, mirror):                                                                                               # cape, arms, shoulders
        shape(im, m([(32, 30), (14, 34), (5, 56), (2, 84), (34, 84)]), (120, 10, 34), (45, 2, 20), edge, lt)
        shape(im, m([(18, 38), (27, 42), (25, 56), (31, 62), (27, 67), (17, 60), (15, 47)]), red, low, edge, lt)
        shape(im, m([(30, 31), (19, 27), (7, 31), (8, 41), (18, 43), (28, 41)]), gold, dgold, edge)
        shape(im, m([(28, 33), (18, 30), (11, 33), (13, 38), (22, 39)]), red, low, edge, lt)
        shape(im, m([(13, 31), (5, 19), (7, 33)]), gold, dgold, edge, curve=False)
    shape(im, [(25, 62), (47, 62), (55, 86), (17, 86)], red, low, edge, lt, curve=False)                                             # robe
    shape(im, [(32, 60), (40, 60), (43, 86), (29, 86)], gold, dgold, edge, curve=False)
    shape(im, [(34, 62), (38, 62), (39.5, 86), (32.5, 86)], (110, 8, 28), (60, 2, 18), edge, curve=False, line=2)
    shape(im, [(23, 35), (36, 31), (49, 35), (49, 50), (44, 62), (28, 62), (23, 50)], red, low, edge, lt)                          # armour
    shape(im, [(24, 57), (48, 57), (47, 64), (25, 64)], gold, dgold, edge, curve=False)
    shape(im, [(36, 35), (44, 41), (36, 55), (28, 41)], gold, dgold, edge, curve=False)
    im = glow(im, lambda d, c: dot(d, 36, 43, 4.5, c), (255, 120, 30), 14, 1.6); d = ImageDraw.Draw(im)
    dot(d, 36, 43, 3.6, edge); dot(d, 36, 43, 2.9, (255, 110, 30)); dot(d, 35.2, 42, 1.1, (255, 245, 200))
    im = glow(im, lambda d, c: d.line(P([(36, 52), (36, 82)]), fill=c, width=70), (255, 110, 20), 24, 1.2)                          # great sword, point down
    shape(im, [(32.6, 63), (39.4, 63), (38.8, 80), (36, 87), (33.2, 80)], (255, 250, 215), (255, 170, 70), (120, 30, 10), curve=False)
    shape(im, [(24, 60), (48, 60), (46, 64), (26, 64)], gold, dgold, edge, curve=False); shape(im, [(34, 50), (38, 50), (38, 61), (34, 61)], (120, 60, 35), (60, 25, 20), edge, curve=False)
    for m in (lambda p: p, mirror): shape(im, m([(29, 52), (37, 52), (37, 58), (29, 59)]), gold, dgold, edge)
    im = flame(im, 36, 15, 24, 20, 0)                                                                                             # crown of fire
    shape(im, [(36, 10), (45, 14), (46, 23), (42, 32), (36, 36), (30, 32), (26, 23), (27, 14)], red, low, edge, lt)
    shape(im, [(26, 18), (24, 5), (31, 12), (36, 1), (41, 12), (48, 5), (46, 18), (36, 21)], gold, dgold, edge, curve=False)
    shape(im, [(28, 20), (36, 23), (44, 20), (43, 26), (36, 28), (29, 26)], (25, 5, 12), (15, 2, 8), edge, curve=False, line=0, shine=0)
    d = ImageDraw.Draw(im); dot(d, 36, 14.5, 2.2, edge); dot(d, 36, 14.5, 1.6, (120, 220, 255))
    for x, s in ((31.8, 1), (40.2, -1)):
        eyes = P([(x - 2.6 * s, 22.4), (x + 2 * s, 24.4), (x - 1.5 * s, 25.4)])
        im = glow(im, lambda d, c: d.polygon(eyes, fill=c), (255, 200, 60), 8, 1.8); ImageDraw.Draw(im).polygon(eyes, fill=(255, 252, 215))
    d = ImageDraw.Draw(im)
    for _ in range(45): dot(d, rnd.uniform(0, 72), rnd.uniform(0, 80), rnd.uniform(.25, .8), rnd.choice(((255, 230, 140), (255, 160, 50))))
    save(im, "crimson_flame_emperor.png")


BOTH = (lambda p: p, mirror)


def rays(im, x, y, n, width, colour, blur=8, power=1.0):
    return glow(im, lambda d, c: [d.polygon(P([(x, y), (x + 95 * math.cos(a - width), y + 95 * math.sin(a - width)),
                                               (x + 95 * math.cos(a + width), y + 95 * math.sin(a + width))]), fill=c)
                                  for a in (math.tau * k / n + .13 for k in range(n))], colour, blur, power)


def sparks(im, seed, n, colours, big=.8):
    rnd, d = random.Random(seed), ImageDraw.Draw(im)
    for _ in range(n): dot(d, rnd.uniform(0, 72), rnd.uniform(0, 80), rnd.uniform(.2, big), rnd.choice(colours))


def slit_eyes(im, left, colour, core=(255, 255, 240)):
    for m in BOTH:
        im = glow(im, lambda d, c: d.polygon(P(m(left)), fill=c), colour, 9, 1.8)
        ImageDraw.Draw(im).polygon(P(m(left)), fill=core)
    return im


def tidal():
    im = radial(36, 24, 62, (120, 220, 240), (6, 24, 80)); edge = (4, 20, 58)
    im = rays(im, 36, 4, 18, .05, (60, 120, 130))
    body, low, lt, belly = (40, 130, 215), (12, 40, 125), (190, 245, 255), (185, 235, 235)
    path = [(66 - 58 * (.5 - .5 * math.cos(t * math.pi)) * (1 - t * .1), 76 - 10 * math.sin(t * math.pi * 1.0)) for t in (k / 40 for k in range(41))]
    path += [(13.8 + 27 * math.sin(t * math.pi * .5) ** 1.6, 76 - 34 * t) for t in (k / 40 for k in range(41))]
    d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(path):                                                                      # fins on the back
        if i % 6 == 0 and 4 < i < 76:
            ax, ay = path[i - 3]; bx, by = path[min(i + 3, 80)]; dx, dy = bx - ax, by - ay; n = math.hypot(dx, dy) or 1
            ox, oy = dy / n, -dx / n
            if i > 40: ox, oy = -abs(ox), -abs(oy) * .3
            d.polygon(P([(ax, ay), (x + ox * 19, y + oy * 19), (bx, by)]), fill=(120, 230, 230), outline=edge)
    for x, y in path: dot(d, x, y, 11.6, edge)
    for k, c in ((1, low), (.86, body), (.6, (80, 175, 240)), (.3, (150, 220, 250))):
        for x, y in path: dot(d, x - (1 - k) * 3, y - (1 - k) * 4, 10.8 * k, c)
    for i, (x, y) in enumerate(path):
        if i % 5 == 2: d.arc(P([(x - 9, y - 9), (x + 9, y + 9)]), 20, 120, fill=low, width=6)
    for x, w, h in ((8, 30, 16), (30, 30, 12), (54, 34, 18), (70, 22, 13)):                                 # waves
        shape(im, [(x - w / 2, 82), (x - w * .3, 80 - h * .5), (x, 80 - h), (x + w * .24, 80 - h * .8), (x + w * .1, 80 - h * .5), (x + w / 2, 82)], (170, 240, 250), (30, 110, 190), edge, (255, 255, 255))
    for m in BOTH:                                                                                         # frill
        for a, b, c in (((28, 34), (6, 12), (20, 40)), ((26, 38), (2, 30), (22, 46)), ((28, 42), (8, 48), (28, 50))):
            shape(im, m([a, b, c]), (150, 245, 235), (30, 130, 180), edge, curve=False)
    shape(im, [(36, 12), (48, 18), (51, 30), (46, 40), (43, 52), (36, 57), (29, 52), (26, 40), (21, 30), (24, 18)], body, low, edge, lt)
    shape(im, [(36, 32), (42, 40), (41, 51), (36, 55), (31, 51), (30, 40)], belly, (90, 160, 200), edge, line=3)
    for m in BOTH:
        shape(im, m([(25, 20), (33, 26), (32, 30), (22, 27)]), (25, 90, 180), low, edge, line=3)
        dot(ImageDraw.Draw(im), *m([(33.6, 48)])[0], .9, edge)
        shape(im, m([(28, 51), (31, 53), (29, 60)]), (255, 255, 250), (190, 220, 235), edge, curve=False, line=3)
    im = slit_eyes(im, [(24, 27), (32, 31), (30, 33.5), (26, 32)], (255, 220, 90))
    gold, dgold = (255, 224, 130), (185, 115, 40)
    shape(im, [(25, 18), (22, 4), (30, 11), (36, 0), (42, 11), (50, 4), (47, 18), (36, 21)], gold, dgold, edge, curve=False)     # crown
    im = glow(im, lambda d, c: dot(d, 36, 14, 3, c), (60, 220, 255), 9, 1.5); d = ImageDraw.Draw(im); dot(d, 36, 14, 2.4, edge); dot(d, 36, 14, 1.8, (130, 240, 255))
    sparks(im, 31, 40, ((230, 255, 255), (150, 225, 255)))
    save(im, "tidal_sovereign.png")


def verdant():
    im = radial(36, 30, 62, (225, 235, 130), (20, 52, 30)); edge = (24, 28, 12)
    im = rays(im, 36, 20, 14, .06, (110, 110, 30)); rnd = random.Random(12)
    for _ in range(60):
        x, y = rnd.uniform(-2, 74), rnd.uniform(-2, 82)
        if abs(x - 36) > 20: shape(im, [(x - 5, y), (x, y - 3), (x + 5, y + 1), (x, y + 3)], (70, 140, 50), (30, 80, 40), (18, 50, 26), line=2)
    im = im.filter(ImageFilter.GaussianBlur(6))
    body, low, lt = (120, 150, 60), (48, 66, 30), (235, 245, 170); wood, dwood = (170, 120, 70), (80, 48, 26)
    shape(im, [(20, 50), (52, 50), (66, 86), (6, 86)], body, low, edge, lt)                                  # neck
    for k in range(5): shape(im, [(27 - k, 56 + 7 * k), (45 + k, 56 + 7 * k), (47 + k, 63 + 7 * k), (36, 66 + 7 * k), (25 - k, 63 + 7 * k)], (215, 200, 130), (140, 115, 60), edge, curve=False, line=3)
    for m in BOTH:
        for a, b, c in (((26, 26), (13, 10), (30, 18)), ((18, 17), (3, 14), (17, 12)), ((14, 12), (12, -2), (20, 14)), ((9, 15.5), (1, 5), (12, 13.5))): shape(im, m([a, b, c]), wood, dwood, edge, curve=False)   # antlers
        for x, y, w in ((17, 40, 13), (14, 50, 14), (16, 60, 13), (12, 70, 15)): shape(im, m([(x + w * .6, y - 3), (x - w * .2, y - 8), (x - w, y + 3), (x + w * .5, y + 5)]), (110, 185, 70), (40, 100, 45), edge, lt)   # mane of leaves
    shape(im, [(36, 14), (48, 19), (54, 31), (48, 42), (46, 56), (36, 66), (26, 56), (24, 42), (18, 31), (24, 19)], body, low, edge, lt)
    shape(im, [(36, 16), (41, 28), (39, 46), (36, 50), (33, 46), (31, 28)], (175, 195, 95), (95, 115, 50), edge, lt, line=3)
    for m in BOTH:
        shape(im, m([(19, 25), (33, 33), (31, 37), (18, 31)]), (85, 110, 45), low, edge, lt, line=4)
        shape(im, m([(33, 52), (29, 49), (27, 54), (31, 56)]), (50, 60, 28), (25, 30, 14), edge, line=3)
        shape(im, m([(26, 56), (30, 60), (27, 68)]), (255, 252, 225), (205, 190, 140), edge, curve=False, line=3)
    ImageDraw.Draw(im).line(P([(26, 57), (31, 61), (36, 62.5), (41, 61), (46, 57)]), fill=edge, width=9, joint="curve")
    im = slit_eyes(im, [(21, 33), (31, 37), (28, 40.5), (23, 38)], (255, 190, 40), (255, 245, 160))
    d = ImageDraw.Draw(im)
    for x in (25.6, 45): d.ellipse(P([(x, 34.6), (x + 1.4, 40)]), fill=(50, 30, 0))
    im = glow(im, lambda d, c: dot(d, 36, 25, 3, c), (120, 255, 120), 10, 1.5); d = ImageDraw.Draw(im)
    dot(d, 36, 25, 2.8, edge); dot(d, 36, 25, 2.1, (120, 240, 120)); dot(d, 35.3, 24.2, .8, (240, 255, 230))
    sparks(im, 9, 40, ((240, 255, 170), (170, 240, 120)))
    save(im, "ancient_verdant_dragon.png")


def tempest():
    im = radial(36, 30, 62, (170, 235, 225), (28, 40, 84)); edge = (18, 34, 58); rnd = random.Random(4)
    for k in range(9): im = glow(im, lambda d, c: d.arc(P([(36 - 9 * k - 6, 40 - 6 * k - 4), (36 + 9 * k + 6, 40 + 6 * k + 4)]), 40 * k, 40 * k + 210, fill=c, width=22), (55, 95, 100), 9)
    for x in (8, 64): bolt(im, (x, 0), (x + (14 if x < 36 else -14), 58), rnd, 6, (150, 230, 255))
    feather, low, lt, gold, dgold = (70, 190, 165), (22, 74, 104), (225, 255, 245), (250, 214, 110), (165, 100, 34)
    for m in BOTH:
        for k in range(7): shape(im, m([(30, 38 + 1.5 * k), (17, 28 + 4 * k), (2 + .5 * k, 4 + 10 * k), (-2 + 1.6 * k, 14 + 10 * k), (12, 40 + 5 * k), (28, 48 + 2 * k)]), (225, 250, 240) if k % 2 else feather, low, edge, lt)
        shape(im, m([(31, 33), (18, 27), (9, 36), (17, 45), (29, 46)]), gold, dgold, edge)
        shape(im, m([(29, 35), (19, 31), (13, 36), (19, 41), (28, 42)]), feather, low, edge, lt, line=3)
    for x in (-1, 0, 1): shape(im, [(36 + 7 * x, 58), (40 + 10 * x, 86), (32 + 10 * x, 86)], feather, low, edge, lt, curve=False)
    shape(im, [(26, 36), (46, 36), (47, 50), (43, 64), (36, 70), (29, 64), (25, 50)], (235, 250, 245), (110, 165, 175), edge, lt)
    for y in (46, 52, 58): ImageDraw.Draw(im).line(P([(29, y), (32.5, y + 3), (36, y), (39.5, y + 3), (43, y)]), fill=(70, 130, 150), width=5, joint="curve")
    for m in BOTH: shape(im, m([(31, 64), (27, 72), (24, 79), (29, 76), (31, 82), (33, 75), (35, 66)]), gold, dgold, edge, curve=False, line=4)
    for a, b in ((-13, -1), (-7, -5), (0, -7), (7, -5), (13, -1)): shape(im, [(33 + a * .3, 14), (36 + a, b + 2), (39 + a * .3, 14)], gold if a % 2 else feather, low, edge, curve=False, line=4)
    shape(im, [(36, 8), (46, 13), (48, 24), (44, 35), (36, 39), (28, 35), (24, 24), (26, 13)], (240, 252, 248), (120, 180, 185), edge, lt)
    for m in BOTH: shape(im, m([(24, 17), (35, 24), (34, 27), (25, 25)]), feather, low, edge, lt, line=4)
    shape(im, [(31, 26), (36, 23), (41, 26), (39, 33), (36, 42), (33, 33)], gold, dgold, edge, (255, 250, 210), curve=False)
    ImageDraw.Draw(im).line(P([(31.5, 28), (36, 32), (40.5, 28)]), fill=edge, width=4)
    im = slit_eyes(im, [(26, 23.5), (32.5, 26.5), (31, 28.5), (27.5, 27.5)], (120, 230, 255))
    im = glow(im, lambda d, c: dot(d, 36, 15, 2.6, c), (120, 255, 220), 9, 1.5); d = ImageDraw.Draw(im); dot(d, 36, 15, 2.3, edge); dot(d, 36, 15, 1.7, (140, 255, 225))
    sparks(im, 8, 30, ((235, 255, 255), (170, 240, 240)), .6)
    save(im, "tempest_sky_sovereign.png")


def radiance():
    im = radial(36, 30, 60, (255, 252, 220), (236, 150, 70)); edge = (110, 66, 40)
    im = rays(im, 36, 30, 24, .035, (120, 110, 60), 6)
    white, wlow, gold, dgold = (255, 255, 250), (225, 185, 140), (255, 218, 110), (190, 120, 40)
    for r in (33, 25): im = glow(im, lambda d, c: d.ellipse(P([(36 - r, 30 - r), (36 + r, 30 + r)]), outline=c, width=12), (255, 230, 150), 8, 1.1); ImageDraw.Draw(im).ellipse(P([(36 - r, 30 - r), (36 + r, 30 + r)]), outline=(255, 252, 225), width=7)
    for m in BOTH:                                                                                         # three pairs of wings
        for y, tip in ((44, (4, 78)), (38, (-2, 44)), (32, (6, 6))):
            for k in range(4):
                q = k * .2; tx, ty = tip[0] + (32 - tip[0]) * q, tip[1] + (y + 4 - tip[1]) * q * .6 + 3 * k
                shape(im, m([(32, y), (20, (y + ty) / 2 - 5), (tx, ty), (20, (y + ty) / 2 + 4), (32, y + 6)]), white, wlow, edge, (255, 255, 255), line=3)
    shape(im, [(30, 32), (42, 32), (45, 52), (55, 86), (17, 86), (27, 52)], white, (240, 195, 135), edge)
    for x in (-10, -4, 4, 10): ImageDraw.Draw(im).line(P([(36 + x * .35, 54), (36 + x, 84)]), fill=(214, 160, 105), width=4)
    shape(im, [(27, 33), (36, 37), (45, 33), (46, 42), (36, 52), (26, 42)], gold, dgold, edge)
    shape(im, [(28, 51), (44, 51), (45, 55), (27, 55)], gold, dgold, edge, curve=False, line=4)
    for m in BOTH:
        shape(im, m([(28, 32), (21, 36), (19, 46), (26, 53), (33, 47), (31, 43), (26, 46), (25, 42), (30, 38)]), white, wlow, edge)
        shape(im, m([(30, 29), (21, 29), (15, 34), (22, 39), (29, 37)]), gold, dgold, edge)
    im = glow(im, lambda d, c: dot(d, 36, 45, 5, c), (255, 250, 190), 22, 1.9)                             # the light in the hands
    ImageDraw.Draw(im).polygon(P([(36 + (9 if n % 4 == 0 else 5 if n % 2 == 0 else 1.8) * math.sin(math.pi * n / 8), 45 - (9 if n % 4 == 0 else 5 if n % 2 == 0 else 1.8) * math.cos(math.pi * n / 8)) for n in range(16)]), fill=(255, 255, 245))
    shape(im, [(36, 7), (46, 12), (49, 26), (45, 38), (41, 32), (31, 32), (27, 38), (23, 26), (26, 12)], (255, 240, 175), (225, 150, 70), edge)
    shape(im, [(36, 13), (42, 17), (42, 25), (36, 31.5), (30, 25), (30, 17)], (255, 240, 226), (235, 190, 165), edge, line=4)
    d = ImageDraw.Draw(im)
    for x in (32.8, 39.2): d.arc(P([(x - 1.9, 20), (x + 1.9, 23.6)]), 10, 170, fill=(120, 60, 40), width=5)
    d.line(P([(34.8, 27.6), (37.2, 27.6)]), fill=(190, 90, 80), width=4)
    shape(im, [(27, 17), (28, 9), (32, 12), (36, 3), (40, 12), (44, 9), (45, 17), (36, 14)], gold, dgold, edge, curve=False)
    dot(d, 36, 11.5, 1.8, edge); dot(d, 36, 11.5, 1.3, (255, 250, 210))
    sparks(im, 17, 45, ((255, 255, 255), (255, 245, 190)))
    save(im, "celestial_radiance.png")


def overlord():
    im = radial(36, 28, 60, (170, 50, 170), (12, 4, 30)); edge = (14, 4, 24); rnd = random.Random(66)
    im = rays(im, 36, 22, 12, .07, (80, 10, 60))
    for x, h in ((4, 60), (20, 44), (52, 44), (68, 60)):
        for k, c in ((1, (70, 16, 130)), (.7, (130, 40, 190)), (.38, (215, 130, 250))): shape(im, [(x - 13 * k, 86), (x - 11 * k, 80 - h * k * .45), (x - 3, 80 - h * k), (x + 4 * k, 80 - h * k * .55), (x + 12 * k, 86)], c, c, c, line=0, shine=0)
    im = im.filter(ImageFilter.GaussianBlur(8))
    skin, low, lt, steel, dsteel = (104, 62, 140), (36, 16, 66), (225, 180, 255), (92, 84, 124), (26, 20, 48)
    for m in BOTH:
        shape(im, m([(30, 36), (20, 20), (4, 4), (-3, 22), (3, 24), (0, 40), (7, 40), (6, 58), (14, 54), (24, 56)]), (96, 24, 92), (30, 6, 44), edge, lt, curve=False)       # wings
        ImageDraw.Draw(im).line(P(m([(24, 34), (4, 5)])), fill=edge, width=9)
        for q in ((1, 24), (4, 41), (11, 55)): ImageDraw.Draw(im).line(P(m([(20, 27), q])), fill=(50, 10, 60), width=5)
        shape(im, m([(18, 44), (28, 46), (26, 58), (32, 66), (27, 72), (16, 62), (14, 52)]), skin, low, edge, lt)
    shape(im, [(25, 60), (47, 60), (56, 86), (16, 86)], (60, 14, 66), (18, 4, 32), edge, lt, curve=False)
    shape(im, [(22, 40), (36, 35), (50, 40), (49, 54), (44, 64), (28, 64), (23, 54)], steel, dsteel, edge, lt)
    for m in BOTH:
        shape(im, m([(30, 36), (17, 32), (7, 39), (10, 48), (22, 49), (30, 45)]), steel, dsteel, edge, lt)
        for a in (0, 6): shape(im, m([(11 + a, 38 - a * .7), (7 + a, 25 - a * .3), (16 + a, 35 - a * .4)]), (235, 215, 200), (140, 100, 110), edge, curve=False, line=4)
    im = glow(im, lambda d, c: dot(d, 36, 50, 5, c), (230, 40, 150), 16, 1.7); d = ImageDraw.Draw(im)
    dot(d, 36, 50, 5, edge); dot(d, 36, 50, 4.1, (190, 20, 110)); d.ellipse(P([(34.9, 46.6), (37.1, 53.4)]), fill=(255, 220, 240))
    for m in BOTH:
        shape(im, m([(28, 17), (17, 14), (12, 4), (17, -4), (17, 4), (22, 9), (31, 11)]), (225, 200, 190), (110, 70, 95), edge, (255, 250, 240))                              # horns
        shape(im, m([(26, 22), (15, 20), (25, 28)]), skin, low, edge, lt, curve=False)
        shape(im, m([(23, 65), (27, 62), (33, 63), (33, 68), (27, 70)]), skin, low, edge, lt)
    shape(im, [(36, 8), (46, 13), (47, 24), (42, 34), (36, 40), (30, 34), (25, 24), (26, 13)], skin, low, edge, lt)
    shape(im, [(27, 14), (31, 6), (34, 11), (36, 3), (38, 11), (41, 6), (45, 14), (36, 18)], (150, 140, 190), (50, 40, 90), edge, lt, curve=False)
    for m in BOTH: shape(im, m([(26, 19), (35, 24), (34, 26.5), (27, 23)]), (60, 28, 92), low, edge, line=3)
    shape(im, [(30, 31), (36, 32.5), (42, 31), (39, 36), (33, 36)], (40, 4, 26), (40, 4, 26), edge, curve=False, line=2, shine=0); d = ImageDraw.Draw(im)
    for x in (31.4, 34.3, 37.7, 40.6): d.polygon(P([(x - 1, 31.8), (x + 1, 31.8), (x, 35)]), fill=(255, 245, 235))
    im = slit_eyes(im, [(27, 23.5), (34, 26.6), (32, 28.4), (28.6, 27)], (255, 40, 90), (255, 225, 200))
    dot(ImageDraw.Draw(im), 36, 13.5, 1.7, edge); dot(ImageDraw.Draw(im), 36, 13.5, 1.2, (255, 60, 130))
    sparks(im, 13, 45, ((240, 180, 255), (200, 90, 230)))
    save(im, "abyssal_overlord.png")


def reversal():
    """A clock that runs backwards; a bolt breaks up and flies back where it came from."""
    im = radial(36, 40, 58, (70, 60, 170), (8, 4, 34)); rnd = random.Random(31)
    for k in range(3):                                              # the spiral of time
        arm = [(36 + math.cos(k * 2.094 - t / 14) * (24 + t * .7), 40 + math.sin(k * 2.094 - t / 14) * (24 + t * .7)) for t in range(0, 50)]
        im = glow(im, lambda d, c: d.line(P(arm), fill=c, width=26), (60, 70, 190), 14)
        ImageDraw.Draw(im).line(P(arm), fill=(120, 150, 255), width=5)
    ring = lambda r, n=48: [(36 + math.cos(i * 2 * math.pi / n) * r, 40 + math.sin(i * 2 * math.pi / n) * r) for i in range(n)]
    im = glow(im, lambda d, c: d.polygon(P(ring(26)), fill=c), (110, 90, 200), 40)
    shape(im, ring(25), (255, 225, 130), (150, 90, 25), (50, 24, 8), (255, 250, 210), curve=False)
    shape(im, ring(20.5), (240, 238, 255), (150, 150, 215), (60, 34, 20), curve=False, shine=40)
    d = ImageDraw.Draw(im)
    for i in range(12):
        a = i * math.pi / 6; r0 = 14.5 if i % 3 == 0 else 16.8
        d.line(P([(36 + math.cos(a) * r0, 40 + math.sin(a) * r0), (36 + math.cos(a) * 19, 40 + math.sin(a) * 19)]), fill=(50, 34, 90), width=13 if i % 3 == 0 else 7)
    for i, w in ((0, 60), (1, 95), (2, 130)):                       # where the hand has just been
        a = -math.pi / 2 + .28 * (3 - i); d.line(P([(36, 40), (36 + math.cos(a) * 15, 40 + math.sin(a) * 15)]), fill=(w + 85, w + 75, 235), width=9)
    shape(im, [(34.6, 42), (35.2, 23), (36, 21), (36.8, 23), (37.4, 42)], (120, 30, 50), (50, 8, 26), (30, 4, 16), curve=False, line=3)
    shape(im, [(37, 41.4), (25.5, 35.2), (24, 33.4), (26.4, 33.6), (38, 38.8)], (120, 30, 50), (50, 8, 26), (30, 4, 16), curve=False, line=3)
    d = ImageDraw.Draw(im); dot(d, 36, 40, 2.6, (50, 24, 8)); dot(d, 36, 40, 1.8, (255, 220, 120))
    turn = [(36 + math.cos(a / 20) * 30.5, 40 + math.sin(a / 20) * 30.5) for a in range(-10, -78, -2)]     # the arrow against the clock
    im = glow(im, lambda d, c: d.line(P(turn), fill=c, width=34), (40, 200, 190), 16, 1.5)
    d = ImageDraw.Draw(im); d.line(P(turn), fill=(20, 60, 80), width=38, joint="curve"); d.line(P(turn), fill=(130, 255, 235), width=24, joint="curve")
    x, y = turn[-1]; head = [(x - 5, y - 3), (x + 5.4, y - 3.4), (x - 1.6, y + 8)]
    shape(im, head, (200, 255, 245), (90, 230, 210), (20, 60, 80), curve=False)
    for i, (x, y) in enumerate(((66, 74), (57, 69), (62, 62), (50, 74), (69, 65))):                          # what is left of the bolt
        s = 4.6 - i * .5; im = glow(im, lambda d, c: dot(d, x, y, s, c), (230, 60, 60), 14, 1.3)
        shape(im, [(x - s, y + 1), (x - .5, y - s), (x + s, y - 1.6), (x + .8, y + s)], (255, 210, 120), (230, 60, 50), (90, 10, 20), curve=False, line=3)
    im = sparks(im, 31, 40, ((190, 240, 255), (150, 130, 255))) or im
    save(im, "temporal_reversal.png")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for draw in (fox, jelly, golem, manta, owl, serpent, suppressor, avenger, collector, guardian, emperor,
                 tidal, verdant, tempest, radiance, overlord, reversal): draw()
