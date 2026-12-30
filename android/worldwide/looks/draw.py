#!/usr/bin/env python3
"""Draws the duel mats and card backs of looks.toml: mat_*.png, 32x32 in 15 colours at most, tiled over the whole field; back_*.png, 19x27, what lies inside the edge of a card.
usage: draw.py            (needs Pillow; the pictures are kept here, so the build does not need this)"""
import math, os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); Z = 16; TAU = 2 * math.pi


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mix(a, b, t): return tuple(round(x + (y - x) * t) for x, y in zip(a, b))
def ramp(*c, n): c = [rgb(x) for x in c]; return [mix(c[min(int(t), len(c) - 2)], c[min(int(t), len(c) - 2) + 1], t - min(int(t), len(c) - 2)) for t in ((len(c) - 1) * i / (n - 1) for i in range(n))]
def field(w, h, colours, f):                                        # f(x, y) from 0 to 1 -> one of the colours
    im = Image.new("RGB", (w, h))
    for y in range(h):
        for x in range(w): im.putpixel((x, y), colours[max(0, min(len(colours) - 1, int(f(x, y) * len(colours))))])
    return im
def wave(x, y, *w): return sum(a * math.sin(TAU * (p * x + q * y) / 32 + s) for a, p, q, s in w)       # whole numbers p, q: it goes on at the edges
class Pen:
    """Draws sixteen times as large; `on` brings it down to single pixels: whole ones, no blur"""
    def __init__(s, w, h, wrap=False): s.w, s.h, s.wrap, s.layers = w, h, wrap, []
    def shape(s, colour, f, cover=.5):
        im = Image.new("L", (s.w * Z, s.h * Z), 0); d = ImageDraw.Draw(im)
        for dx in ((-s.w, 0, s.w) if s.wrap else (0,)):
            for dy in ((-s.h, 0, s.h) if s.wrap else (0,)): f(d, lambda x, y, dx=dx, dy=dy: ((x + dx) * Z, (y + dy) * Z))
        s.layers.append((colour, im.resize((s.w, s.h), Image.BOX), cover)); return s
    def poly(s, c, p, **k): return s.shape(c, lambda d, at: d.polygon([at(*q) for q in p], 255), **k)
    def line(s, c, p, w=1, **k): return s.shape(c, lambda d, at: d.line([at(*q) for q in p], 255, int(w * Z), "curve"), **k)
    def disc(s, c, x, y, r, ry=None, **k): return s.shape(c, lambda d, at: d.ellipse([at(x - r, y - (ry or r)), at(x + r, y + (ry or r))], 255), **k)
    def ring(s, c, x, y, r, w=1, ry=None, **k): return s.shape(c, lambda d, at: d.ellipse([at(x - r, y - (ry or r)), at(x + r, y + (ry or r))], None, 255, int(w * Z)), **k)
    def on(s, im):
        for c, m, cover in s.layers:
            c = rgb(c)
            for y in range(s.h):
                for x in range(s.w):
                    if m.getpixel((x, y)) >= 255 * cover: im.putpixel((x, y), c)
        return im
def star(x, y, r, n=5, inner=.45, turn=0): return [(x + (r if i % 2 == 0 else r * inner) * math.sin(math.pi * i / n + turn), y - (r if i % 2 == 0 else r * inner) * math.cos(math.pi * i / n + turn)) for i in range(2 * n)]
def tri(x, y, r, turn=0): return [(x + r * math.sin(TAU * i / 3 + turn), y - r * math.cos(TAU * i / 3 + turn)) for i in range(4)]

MAT, BACK = {}, {}
def mat(f): MAT[f.__name__] = f
def back(f): BACK[f.__name__] = f
glow = lambda c, n=5, x0=9.5, y0=13.5, r=17: field(19, 27, ramp(*c, n=n), lambda x, y: 1 - min(.999, math.hypot((x + .5 - x0) * 1.25, y + .5 - y0) / r))        # brighter in the middle


# ---- mats: quiet, so that the cards stay easy to see ----
@mat
def circle():
    im = field(32, 32, ramp("1a0c30", "2a1448", "381c5c", n=4), lambda x, y: .5 + wave(x, y, (.25, 1, 1, 0), (.2, 1, -1, 1)))
    p = Pen(32, 32, True); p.ring("7a4cc0", 16, 16, 14.5, 1).ring("5a3494", 16, 16, 11.6, .9)
    for t in (0, math.pi): p.line("9a6ae0", tri(16, 16, 11, t), .9)
    return p.disc("c8a4ff", 16, 16, 1.6).disc("5a3494", 0, 0, 2).on(im)
@mat
def dragon():
    p = Pen(32, 32)
    for r in range(11, -2, -1):                                     # scales, the upper row over the lower one
        for c in range(-1, 5): x, y = 8 * c + 4 * (r % 2), 4 * r; p.disc("a8d0f0", x, y, 4.7, 5.6).disc("5c8cc0" if (c % 4 + r) % 2 else "6c9ccc", x, y - 1.1, 4.4, 5.2)
    return p.on(field(32, 32, [rgb("5c8cc0")], lambda x, y: 0))
@mat
def embers():
    im = field(32, 32, ramp("120404", "2a0806", "4a0e08", "701408", n=6), lambda x, y: .42 + wave(x, y, (.2, 1, 1, 0), (.17, 2, -1, 2), (.12, 1, 3, 1)))
    p = Pen(32, 32, True)
    for x, y, s in ((7, 12, 1), (22, 27, 1.15), (25, 7, .7)): p.poly("a82410", [(x, y - 7 * s), (x + 3 * s, y - 1 * s), (x + 2 * s, y + 3 * s), (x - 2 * s, y + 3 * s), (x - 3 * s, y)]).poly("e86018", [(x, y - 3 * s), (x + 1.4 * s, y + 1 * s), (x, y + 2.6 * s), (x - 1.4 * s, y + 1 * s)])
    return p.on(im)
def feather(p, x, y, s, a, light, dark, stem):
    c, d = math.cos(a), math.sin(a); q = lambda u, v: (x + s * (u * c - v * d), y + s * (u * d + v * c))
    p.poly(light, [q(0, -8), q(2.6, -4), q(2.8, 1), q(1.6, 5), q(-1.6, 5), q(-2.8, 1), q(-2.4, -4)]).poly(dark, [q(0, -8), q(2.6, -4), q(2.8, 1), q(1.6, 5), q(0, 5)]).line(stem, [q(0, -5), q(0, 9)], .9)
@mat
def feathers():
    im = field(32, 32, ramp("2c7c86", "3c94a0", "54aab2", n=4), lambda x, y: .5 + wave(x, y, (.25, 0, 1, 0), (.15, 1, 1, 0)))
    p = Pen(32, 32, True); feather(p, 8, 9, .95, .6, "b8e0d8", "8cc8c4", "f0fff8"); feather(p, 24, 24, .95, -.7, "b8e0d8", "8cc8c4", "f0fff8"); return p.on(im)
@mat
def comic():
    im = field(32, 32, [rgb("f2d470")], lambda x, y: 0); p = Pen(32, 32, True)
    for y in range(0, 32, 4):
        for x in range(0, 32, 4): p.disc("e8b850", x + (2 if y % 8 else 0), y, 1.1)
    p.poly("282030", star(16, 16, 14.5, 8, .62)).poly("e85868", star(16, 16, 12.6, 8, .62)).poly("f8f0e0", star(16, 16, 8.6, 8, .68))
    return p.disc("282030", 13.6, 14.6, 1.1, 1.9).disc("282030", 18.4, 14.6, 1.1, 1.9).shape("282030", lambda d, at: d.arc([at(11.6, 12.5), at(20.4, 20.6)], 25, 155, 255, int(1.1 * Z))).on(im)
@mat
def rod():
    im = field(32, 32, ramp("180820", "2a1034", "3c1a44", n=4), lambda x, y: .5 + wave(x, y, (.2, 1, 0, 0), (.25, 0, 2, 0)))
    p = Pen(32, 32, True)
    for x, y in ((8, 8), (24, 24)):
        p.poly("a87820", [(x - 7, y - 4.5), (x - 2, y - 2), (x - 2, y + 2), (x - 5, y + 1)]).poly("a87820", [(x + 7, y - 4.5), (x + 2, y - 2), (x + 2, y + 2), (x + 5, y + 1)]).disc("d8a838", x, y, 3).disc("3c1a44", x, y, 1.6, 1).disc("f8e8a0", x, y, .7).line("a87820", [(x, y + 3), (x, y + 7)], 1.6)
    return p.on(im)
@mat
def sanctuary(): return Image.open(os.path.join(HERE, "../fields/sanctuary.png")).convert("RGB")
@mat
def sky():
    im = field(32, 32, ramp("3c0a10", "5c1014", "82181a", "a42822", n=6), lambda x, y: .5 + wave(x, y, (.24, 1, 1, 0), (.16, 2, 1, 1), (.1, 1, -2, 2)))
    p = Pen(32, 32, True)
    for x, y in ((2, 3), (18, 19)): b = [(x + 9, y - 4), (x + 5, y + 2), (x + 9, y + 3), (x + 3, y + 11)]; p.line("d86838", b, 2).line("ffe0a0", b, .9)
    return p.on(im)
@mat
def stone():
    p = Pen(32, 32, True); im = field(32, 32, [rgb("34507c")], lambda x, y: 0)
    for x, y, w, h, c in ((0, 0, 19, 10, "3c5c8c"), (19, 0, 13, 10, "385684"), (-6, 10, 16, 12, "40629a"), (10, 10, 16, 12, "3a588a"), (3, 22, 21, 10, "3e6094"), (24, 22, 11, 10, "385684")):
        p.poly(c, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]).line("6488bc", [(x + .5, y + h - 1), (x + .5, y + .5), (x + w - 1, y + .5)], 1).line("1c2c4c", [(x + .5, y + h - .5), (x + w - .5, y + h - .5), (x + w - .5, y + .5)], 1)
    return p.poly("8cb4e4", [(12.6, 16), (16, 13.4), (20, 13.4), (23.4, 16), (20, 18.6), (16, 18.6)]).disc("1c2c4c", 18, 16, 1.6).on(im)
@mat
def sun():
    im = field(32, 32, ramp("a86c10", "c08418", "d49c24", n=4), lambda x, y: .5 + .45 * math.cos(math.hypot(x - 15.5, y - 15.5) / 4))
    p = Pen(32, 32, True)
    for i in range(12): a = TAU * i / 12; p.line("ecc448", [(16 + 7.5 * math.cos(a), 16 + 7.5 * math.sin(a)), (16 + (15 if i % 2 else 12) * math.cos(a), 16 + (15 if i % 2 else 12) * math.sin(a))], 1.2)
    return p.disc("f4d868", 16, 16, 6).ring("a05c08", 16, 16, 6, 1).disc("fff4b0", 16, 16, 2.6).on(im)
@mat
def puzzle():
    im = field(32, 32, ramp("b89454", "c4a264", "ceae74", n=4), lambda x, y: (x * 7 + y * 13 + x * y * 3) % 17 / 17)
    p = Pen(32, 32, True); d = "8a6830"
    p.line(d, [(0, .5), (32, .5)], 1).line(d, [(0, 16.5), (32, 16.5)], 1)
    p.line(d, [(2.5, 7.5), (5.5, 4.5), (10.5, 4.5), (13.5, 7.5), (10.5, 9.5), (5.5, 9.5), (2.5, 7.5)], 1).disc(d, 8, 7, 1.3).line(d, [(6.5, 9.5), (6.5, 13.5)], 1).line(d, [(9.5, 9.5), (12.5, 12.5), (13.5, 11.5)], 1)       # an eye
    p.line(d, tri(24, 10, 6, math.pi), 1).line(d, [(21.5, 9.6), (26.5, 9.6)], 1)                    # the Puzzle
    p.ring(d, 8, 22, 2.4, 1, 2.8).line(d, [(8, 24), (8, 30.5)], 1.1).line(d, [(4.5, 26.5), (11.5, 26.5)], 1)      # an ankh
    p.line(d, [(18, 22), (20, 20.5), (22, 22), (24, 20.5), (26, 22), (28, 20.5), (30, 22)], 1).line(d, [(18, 26), (20, 24.5), (22, 26), (24, 24.5), (26, 26), (28, 24.5), (30, 26)], 1)
    return p.on(im)
@mat
def circuit():
    im = field(32, 32, ramp("16202c", "1c2a38", n=2), lambda x, y: ((x // 8 + y // 8) % 2) * .6); p = Pen(32, 32, True)
    for l in ([(0, 5.5), (9.5, 5.5), (14.5, 10.5), (14.5, 21.5), (19.5, 26.5), (32, 26.5)], [(0, 26.5), (6.5, 26.5), (6.5, 14.5)], [(32, 5.5), (24.5, 5.5), (24.5, 17.5)], [(19.5, 0), (19.5, 12.5)], [(19.5, 32), (19.5, 30)]): p.line("2c7898", l, 1)
    for x, y in ((6.5, 14.5), (24.5, 17.5), (19.5, 12.5)): p.disc("60d8f0", x, y, 1.6)
    return p.disc("48606c", 14.5, 16, 3).disc("a0f0ff", 14.5, 16, 1.2).on(im)
@mat
def throne():
    p = Pen(32, 32, True); im = field(32, 32, [rgb("2c2438")], lambda x, y: 0)
    p.poly("3a304a", [(16, 0), (32, 16), (16, 32), (0, 16)]).line("584a6c", [(16, .5), (31.5, 16), (16, 31.5), (.5, 16), (16, .5)], 1)
    for x, y in ((16, 16), (0, 0)): p.poly("b89040", [(x - 6, y - 4), (x - 3, y), (x, y - 5.5), (x + 3, y), (x + 6, y - 4), (x + 4.6, y + 4), (x - 4.6, y + 4)]).line("e8c870", [(x - 4.6, y + 3.4), (x + 4.6, y + 3.4)], 1)
    return p.on(im)
@mat
def arena():
    im = field(32, 32, ramp("142a5c", "1c3874", n=2), lambda x, y: ((x + y) // 8 % 2) * .6); p = Pen(32, 32, True)
    p.ring("4c74c0", 16, 16, 13.5, 1); return p.poly("806020", star(16, 16.4, 10.4)).poly("d8b048", star(16, 16.4, 8.8)).poly("f8e498", star(16, 16.4, 4.4)).on(im)
@mat
def skyline():
    im = field(32, 32, ramp("0a1030", "141c48", "24285c", n=4), lambda x, y: y / 32); p = Pen(32, 32, True)
    for x, w, h in ((0, 6, 12), (6, 5, 20), (11, 7, 9), (18, 4, 23), (22, 6, 14), (28, 4, 18)):
        p.poly("060a1c", [(x, 32 - h), (x + w, 32 - h), (x + w, 32), (x, 32)])
        for i in range(x + 1, x + w - 1, 2):
            for j in range(34 - h, 31, 3):
                if (i * 5 + j * 3) % 7 < 3: p.poly("e0b850" if (i + j) % 3 else "7090c8", [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)])
    for x, y in ((3, 4), (14, 6), (26, 3), (10, 1)): p.poly("a0b0e0", [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)])
    return p.on(im)

def sword(p, x, y, u, v, light, dark, grip, wide=1.6):              # from the pommel to the tip
    l = math.hypot(u - x, v - y); a, b = (u - x) / l, (v - y) / l; q = lambda s, t: (x + a * s - b * t, y + b * s + a * t)
    p.poly(dark, [q(l * .3, -wide), q(l * .88, -wide), q(l, 0), q(l * .88, wide), q(l * .3, wide)]).poly(light, [q(l * .3, -wide), q(l * .88, -wide), q(l, 0), q(l * .3, 0)])
    return p.line(grip, [q(0, 0), q(l * .28, 0)], wide * 1.3).line(grip, [q(l * .28, -wide * 2.4), q(l * .28, wide * 2.4)], 1.4)
@mat
def blades():
    im = field(32, 32, ramp("101a40", "1a2858", n=2), lambda x, y: ((x - y) // 8 % 2) * .6); p = Pen(32, 32, True)
    p.line("7c1c24", [(0, 0), (32, 0)], 2).line("7c1c24", [(0, 0), (0, 32)], 2)
    sword(p, 5, 27, 26, 5, "c0c8d8", "7c88a4", "b89040"); sword(p, 27, 27, 6, 5, "c0c8d8", "7c88a4", "b89040"); return p.on(im)


# ---- backs: one picture each, in 11 colours beside black, white and two greys ----
@back
def circle():
    p = Pen(19, 27).ring("b088f8", 9.5, 13.5, 8.6, 1).ring("7a4cc0", 9.5, 13.5, 6.9, .9)
    for t in (0, math.pi): p.line("f0d060", tri(9.5, 13.5, 6.8, t), 1)
    for x, y in ((2, 2), (17, 2), (2, 25), (17, 25)): p.disc("b088f8", x, y, 1.1)
    return p.disc("ffffff", 9.5, 13.5, 1.2).on(glow(("180828", "341458", "542488")))
@back
def dragon():                                                       # its eye
    p = Pen(19, 27).poly("f8f8f8", [(0, 14), (5, 7), (11, 5.4), (19, 9), (15.5, 17.5), (9.5, 20.5), (4, 18.6)]).poly("104878", [(2, 14), (6, 8.8), (11, 7.4), (16.6, 10), (14, 16.6), (9.5, 18.8), (5, 17.2)]).disc("38a0e8", 9.7, 13.2, 4.6, 5).disc("a0e8ff", 9.7, 13.2, 2.8, 4).disc("000000", 9.7, 13.2, 1.1, 4.4).disc("f8f8f8", 7.4, 10.8, .9)
    for x in (2, 7, 12, 17): p.poly("c8e4f8", [(x - 2, 0), (x + 2, 0), (x, 3.6)]).poly("c8e4f8", [(x - 2, 27), (x + 2, 27), (x, 23.4)])
    return p.on(glow(("4c7cb0", "6c9ccc", "8cbce4"), 3))
@back
def embers():
    p = Pen(19, 27).poly("a01810", [(9.5, .8), (13, 7), (16.4, 9), (17.6, 17), (13.6, 25.6), (5.4, 25.6), (1.4, 17), (3.4, 9.6), (6.4, 11)]).poly("e05014", [(9.8, 6), (12.6, 11.6), (15, 14), (14.6, 20), (12, 24.4), (7, 24.4), (4, 19.6), (4.6, 14.4), (7.2, 15)]).poly("f8b020", [(9.6, 13), (12, 17), (12.4, 21), (10.6, 23.8), (8.2, 23.8), (6.8, 20.4)])
    return p.disc("000000", 9.6, 19, 1, 2.8).on(glow(("080202", "200404", "3c0808"), 3))
@back
def feathers():
    p = Pen(19, 27); feather(p, 9.5, 12.6, 1.35, .38, "f0fff8", "a0dcd0", "e8a838")
    for x, y in ((2, 20), (15.4, 5), (4.6, 3.6)): p.poly("ffffff", star(x, y, 1.9, 4, .35))
    return p.on(glow(("14505c", "248088", "48aca8")))
@back
def comic():
    p = Pen(19, 27)
    for i in range(12): a = TAU * i / 12; p.poly("f078a0", [(9.5, 13.5), (9.5 + 24 * math.cos(a), 13.5 + 24 * math.sin(a)), (9.5 + 24 * math.cos(a + TAU / 24), 13.5 + 24 * math.sin(a + TAU / 24))])
    return p.poly("000000", star(9.5, 14, 9.9, 5, .56)).poly("f8d838", star(9.5, 14, 8.3, 5, .56)).disc("ffffff", 7.5, 12.8, 1.5, 2.1).disc("ffffff", 11.5, 12.8, 1.5, 2.1).disc("000000", 7.9, 13.2, .8, 1.2).disc("000000", 11.1, 13.2, .8, 1.2).poly("c02838", [(6.6, 16), (12.4, 16), (11, 18.2), (8, 18.2)]).on(field(19, 27, [rgb("d84880")], lambda x, y: 0))
@back
def rod():
    p = Pen(19, 27).line("a87010", [(9.5, 11), (9.5, 25)], 2.6).line("f0c848", [(9, 11), (9, 24.6)], 1)
    p.poly("e0a828", [(.6, 3), (6.4, 6), (6, 11), (3, 10)]).poly("e0a828", [(18.4, 3), (12.6, 6), (13, 11), (16, 10)]).line("a87010", [(1.8, 4.6), (6, 9.4)], .9).line("a87010", [(17.2, 4.6), (13, 9.4)], .9)
    return p.disc("e0a828", 9.5, 8.5, 4.6).disc("fff0b0", 9.5, 8.5, 3.2, 1.9).disc("501060", 9.5, 8.5, 1.4, 1.5).poly("e0a828", [(6.6, 15), (12.4, 15), (11.4, 17), (7.6, 17)]).on(glow(("140418", "30103c", "501c60")))
@back
def ring():
    p = Pen(19, 27).ring("d8a030", 9.5, 11.5, 8.2, 1.8).line("f0cc60", [(9.5, 5.5), (5.5, 14.5), (13.5, 14.5), (9.5, 5.5)], 1.05).disc("ffffff", 9.5, 12, 1.1)
    for x, y, u, v in ((2.6, 16.4, .8, 21.4), (5.6, 19, 4.6, 24.4), (9.5, 19.8, 9.5, 26.4), (13.4, 19, 14.4, 24.4), (16.4, 16.4, 18.2, 21.4)): p.poly("d8a030", [(x - 1.1, y), (x + 1.1, y), (u, v)], cover=.4)
    return p.on(glow(("0c0208", "2c0818", "58102c")))
@back
def sky():                                                          # Thunder Force
    b = [(12.6, 1), (4.4, 14), (8.6, 14), (5.6, 26), (15.2, 10.6), (10.6, 10.6), (15.4, 1)]
    p = Pen(19, 27).disc("c84030", 3, 4, 5, 3).disc("c84030", 16, 5.4, 5, 3).disc("e07050", 5, 2, 4.6, 2.4).disc("e07050", 14.6, 2.4, 4.6, 2.4)
    p.line("e07050", [(1, 11), (4, 15), (2.4, 18), (4.6, 23)], 1).line("e07050", [(17.6, 13), (15, 17), (17, 20), (15, 25)], 1)
    return p.poly("ffb030", b).poly("fff4b0", [(12.8, 2.4), (6.6, 13), (10, 13), (7.6, 21), (13, 11.8), (9.4, 11.8), (14, 2.4)]).on(glow(("38080c", "681414", "983024")))
@back
def stone():                                                        # an obelisk
    p = Pen(19, 27).poly("182848", [(9.5, 1), (14.4, 6), (15.6, 24), (3.4, 24), (4.6, 6)]).poly("5880c0", [(9.5, 2.6), (13, 6.4), (9.5, 6.4)]).poly("88b0e8", [(9.5, 2.6), (6, 6.4), (9.5, 6.4)]).poly("3c64a4", [(9.5, 7), (13.2, 7), (14.2, 23), (9.5, 23)]).poly("6c98d8", [(9.5, 7), (5.8, 7), (4.8, 23), (9.5, 23)]).disc("f0f8ff", 9.5, 12, 2.6, 1.6).disc("c02020", 9.5, 12, 1.1)
    return p.line("182848", [(7.4, 17), (11.6, 17)], 1).line("182848", [(7, 20), (12, 20)], 1).on(glow(("0c1430", "1c3060", "30508c"), 4))
@back
def sun():
    p = Pen(19, 27)
    for i in range(16): a = TAU * i / 16; r = 13 if i % 2 == 0 else 10; p.poly("f0b828", [(9.5 + 5 * math.cos(a - .16), 13.5 + 5 * math.sin(a - .16)), (9.5 + r * math.cos(a), 13.5 + r * math.sin(a)), (9.5 + 5 * math.cos(a + .16), 13.5 + 5 * math.sin(a + .16))])
    return p.disc("a04808", 9.5, 13.5, 6).disc("f8d848", 9.5, 13.5, 5).disc("fff8c0", 8.6, 12.4, 2.6).on(glow(("702808", "a04c0c", "c87818"), 4))
@back
def circuit():
    p = Pen(19, 27)
    for l in ([(4.5, 0), (4.5, 6), (7, 9)], [(14.5, 0), (14.5, 6), (12, 9)], [(4.5, 27), (4.5, 21), (7, 18)], [(14.5, 27), (14.5, 21), (12, 18)], [(0, 13.5), (4, 13.5)], [(15, 13.5), (19, 13.5)]): p.line("30a0c0", l, 1)
    for i in range(8): a = TAU * i / 8 + .39; p.disc("8898a8", 9.5 + 5.9 * math.cos(a), 13.5 + 5.9 * math.sin(a), 1.4)
    return p.disc("8898a8", 9.5, 13.5, 5.8).ring("d8e4f0", 9.5, 13.5, 5, .9).disc("102030", 9.5, 13.5, 3.6).disc("60e0f8", 9.5, 13.5, 2.2).disc("ffffff", 9, 13, .9).on(glow(("0c1420", "182838", "284054"), 3))
@back
def crown():
    p = Pen(19, 27).poly("60400c", [(.8, 6), (5.2, 11), (9.5, 3), (13.8, 11), (18.2, 6), (16.4, 21), (2.6, 21)]).poly("e8b838", [(2.4, 9.4), (5.6, 13), (9.5, 6), (13.4, 13), (16.6, 9.4), (15.2, 19.8), (3.8, 19.8)]).poly("a87818", [(4, 17), (15, 17), (15, 19.8), (4, 19.8)])
    for x, c in ((5.6, "e03030"), (9.5, "40a0f0"), (13.4, "40c060")): p.disc(c, x, 18.4, 1.1)
    return p.disc("f8f0b0", 9.5, 4, 1.2).on(glow(("18101c", "302040", "4c3464"), 4))
@back
def arena():
    p = Pen(19, 27).poly("c89828", [(4.4, 5), (14.6, 5), (13.4, 13), (10.8, 15.4), (10.8, 19), (13.6, 21), (13.6, 23), (5.4, 23), (5.4, 21), (8.2, 19), (8.2, 15.4), (5.6, 13)]).ring("c89828", 4.4, 8.6, 2.8, 1.1).ring("c89828", 14.6, 8.6, 2.8, 1.1).poly("f8e088", [(6, 6), (8, 6), (8.4, 13.4), (6.8, 12.4)])
    return p.poly("ffffff", star(10, 9.4, 2.6)).on(glow(("0c1c4c", "183880", "2c5cb4")))
@back
def skyline():
    p = Pen(19, 27).disc("f0e8b0", 13, 6, 3.6).disc("202860", 14.8, 5, 3)
    for x, w, h in ((0, 5, 10), (5, 4, 16), (9, 4, 8), (13, 3, 14), (16, 3, 9)):
        p.poly("04060c", [(x, 27 - h), (x + w, 27 - h), (x + w, 27), (x, 27)])
        for i in range(x + 1, x + w, 2):
            for j in range(29 - h, 27, 3):
                if (i * 5 + j * 3) % 7 < 5: p.poly("f0b840", [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)])
    for x, y in ((2, 3), (6, 7), (3, 11), (8, 2)): p.poly("ffffff", [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)])
    return p.on(field(19, 27, ramp("101440", "202860", "403878", "704880", n=4), lambda x, y: y / 27))

@back
def rival():                                                        # a sword, and a mark where a name should be
    p = Pen(19, 27); p.poly("a02028", [(0, 0), (19, 0), (19, 4), (0, 23)]); sword(p, 3, 24.5, 16.6, 2.4, "f0f4ff", "98a8c8", "d8a838", 1.7)
    p.disc("101830", 9.5, 14.5, 5.2).ring("d8a838", 9.5, 14.5, 5.2, 1)
    return p.shape("ffffff", lambda d, at: d.arc([at(7, 11), at(12, 15.6)], 180, 450, 255, int(1.3 * Z))).line("ffffff", [(9.5, 15), (9.5, 16.6)], 1.2).disc("ffffff", 9.5, 18, .7).on(glow(("0c1434", "182450", "28386c"), 3))


if __name__ == "__main__":
    for kind, all_ in (("mat", MAT), ("back", BACK)):
        for n, f in all_.items():
            im = f(); im.save(os.path.join(HERE, f"{kind}_{n}.png")); c = len(im.getcolors())
            if c > 15: print(f"{kind} {n}: {c} colours")
