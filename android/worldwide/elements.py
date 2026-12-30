#!/usr/bin/env python3
"""The blows of the battle scene: one film and one sound for each attribute, drawn and mixed here from nothing. The format is that of ../gba/films.py.

python3 elements.py [folder for a sheet of each]        makes elements.xz; make_wwe.py lays it (lay); hack/elements.c shows it

elements.xz, unpacked: six times {film, sound, end of the sound}, places from the start; order: Light, Dark, Water, Fire, Earth, Wind, as the game counts them."""
import lzma, os, struct, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
AT, LIMIT = 0x1A16000, 0x1C00000
NAMES = ["light", "dark", "water", "fire", "earth", "wind"]
W, H, CX, CY = 256, 160, 128, 82                                    # the middle of the card that is hit
LENGTH, HIT = 44, 8                                                 # frames; when it lands
RATE = 16777216 / 839
Y, X = np.mgrid[0:H, 0:W].astype(float); DX, DY = X - CX, Y - CY; R, A = np.hypot(DX, DY), np.arctan2(DY, DX)
CARD = np.clip((58 - abs(DX)) / 14, 0, 1)                           # as wide as the card, soft at the sides


def field(seed, cell):                                              # soft noise that repeats, 0..1
    g = np.random.default_rng(seed).random((256 // cell, 256 // cell)); n = len(g)
    def at(x, y):
        x, y = x / cell, y / cell; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        q = lambda a, b: g[(j + b) % n, (i + a) % n]
        return (q(0, 0) * (1 - u) + q(1, 0) * u) * (1 - v) + (q(0, 1) * (1 - u) + q(1, 1) * u) * v
    return at
N = [field(1, 32), field(2, 16), field(3, 8), field(4, 16)]
def ramp(v, *stops):                                                # (value, colour) -> light
    s = np.array([a for a, _ in stops]); c = np.array([[int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)] for _, h in stops]); return np.stack([np.interp(v, s, c[:, k]) for k in range(3)], -1)
def step(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
class Picture:
    def __init__(self): self.c, self.a = np.zeros((H, W, 3)), np.zeros((H, W, 1))
    def light(self, rgb): self.c = np.clip(self.c + rgb, 0, 1)
    def solid(self, rgb, mask): m = mask[..., None]; self.c = self.c * (1 - m) + rgb * m; self.a = self.a * (1 - m) + m
    def out(self): return np.concatenate([self.c, self.a], -1)
def parts(seed, n): return np.random.default_rng(seed).random((n, 5))
def fades(t, a=LENGTH - 14): return 1 - step(a, LENGTH - 2, t)


def fire(t, p):
    s = t - HIT
    if s < 0:                                                       # a ball falls in from above, with a tail
        y = CY - 100 + 100 * (t / HIT) ** 1.5; d = np.hypot(DX, (Y - y) * np.where(Y < y, .35, 1)); v = np.clip(1.25 - d / 20 - .45 * N[2](X, Y + 9 * t), 0, 1); p.light(ramp(v, (0, "000000"), (.3, "a01800"), (.6, "ff7010"), (1, "ffffc0"))); return
    n = .55 * N[1](X, Y * .7 + 7 * t) + .3 * N[2](X + 3 * np.sin(Y / 9 + t / 3), Y + 11 * t) + .15 * N[0](X, Y + 5 * t); up = (150 - Y) / (40 + 115 * step(0, 9, s))
    v = np.clip((1.18 - up * .78 - (abs(DX) / 56) ** 2.2) * 1.15 + (n - .5) * 1.7, 0, 1) * fades(t) * (Y < 154)
    burst = np.clip(1.2 - abs(R - 9 * s) / (13 + s) - s / 11, 0, 1)
    p.light(ramp(np.maximum(v, burst * .9), (0, "000000"), (.25, "701000"), (.5, "e04000"), (.75, "ff9820"), (1, "ffffb0")))
    for a, b, c, e, f in parts(5, 16):                              # sparks
        q = s - 12 * e
        if 0 < q < 22: p.light(ramp(np.clip(2.2 - np.hypot(X - (CX - 52 + 104 * a + 6 * np.sin(q / 3 + 9 * f)), Y - (140 - q * (2.5 + 3.5 * b))), 0, 1) * (1 - q / 22), (0, "000000"), (1, "ffd060")))


def water(t, p):
    s = t - HIT
    if s < 0:                                                       # it gathers overhead
        y = 4 + 60 * (t / HIT) ** 2; v = np.clip(1.3 - np.hypot(DX / 46, (Y - y) / 20) - .3 * N[2](X - 4 * t, Y), 0, 1) * step(0, 4, t); p.light(ramp(v, (0, "000000"), (.4, "0840a0"), (1, "90d8ff"))); return
    fall = CARD * np.clip(1.15 - s / 24, 0, 1); streak = .5 * N[1](X * 2.4, Y * .35 - 12 * t) + .5 * N[2](X * 2, Y * .5 - 15 * t); v = fall * step(.3, .85, streak + .12)
    p.light(ramp(v, (0, "000000"), (.35, "0838a0"), (.7, "2888e8"), (1, "d8f8ff")))
    crest = 118 - 62 * np.sin(min(1, s / 16) * np.pi * .62) + 34 * step(16, 34, s) + 9 * np.sin(X / 9 + t * .6) + 10 * (N[2](X + 5 * t, Y * 0) - .5)      # and the wave stands up below
    d = Y - crest; wide = np.clip((78 - abs(DX)) / 24, 0, 1); body = wide * step(0, 3, d) * (Y < 155) * fades(t)
    p.light(ramp(body * (.42 + .3 * N[1](X - 3 * t, Y + 2 * t)), (0, "000000"), (.5, "0848b0"), (1, "40a8f8"))); p.light(ramp(wide * np.clip(1 - abs(d - 2) / 3.5, 0, 1) * fades(t), (0, "000000"), (1, "d0f4ff")))
    for a, b, c, e, f in parts(7, 26):                              # drops
        q = s - 5 * e; vx, vy = (a - .5) * 9, -3.5 - 6 * b; x, y = CX + (a - .5) * 50 + vx * q, 100 + vy * q + .30 * q * q
        if 0 < q < 32: p.light(ramp(np.clip(1.6 + 1.6 * c - np.hypot(X - x, (Y - y) * .75), 0, 1) * fades(t), (0, "000000"), (.5, "50b0ff"), (1, "f0ffff")))


def wind(t, p):
    for k, (start, turn, size) in enumerate(((2, -.6, 1), (8, .75, -1), (14, -.05, 1), (20, -1.1, -1))):               # four crescents, one after the other
        q = t - start
        if not 0 <= q < 15: continue
        c, s = np.cos(turn), np.sin(turn); u, v = c * DX + s * DY, -s * DX + c * DY; along = size * u; head = -90 + 17 * q
        bow = v + 13 - (along / 25) ** 2 * 1.6; width = np.clip(12 * (1 - (along / 82) ** 2), .2, 9); cut = np.clip(1 - abs(bow) / width, 0, 1) * step(head - 95, head, along) * (along < head)
        p.light(ramp(cut * (1 - step(8, 15, q)), (0, "000000"), (.3, "187850"), (.65, "70e8a8"), (1, "f8fff8")))
    turn = A * 2 - R / 13 + t * .75; swirl = np.clip(1.5 * np.sin(turn) - .7, 0, 1) * np.clip(1 - abs(R - 44) / 34, 0, 1) * step(4, 14, t) * fades(t); p.light(ramp(swirl * 1.2, (0, "000000"), (.5, "30a070"), (1, "d0ffe8")))
    for a, b, c, e, f in parts(9, 14):                              # leaves in it
        g = 6.28 * a + t * (.22 + .1 * b); r = 22 + 46 * c; x, y = CX + r * np.cos(g), CY + r * .8 * np.sin(g); w = g * 2
        d = np.hypot((X - x) * np.cos(w) + (Y - y) * np.sin(w), 2.4 * (-(X - x) * np.sin(w) + (Y - y) * np.cos(w))); p.light(ramp(np.clip(3.6 - d, 0, 1) * step(3, 9, t) * fades(t), (0, "000000"), (1, "58d870")))


def earth(t, p):
    s = t - HIT + 3; shake = 2 * np.sin(t * 2.1)
    dust = np.clip(1 - np.hypot(DX / (34 + 2.6 * max(s, 0)), (Y - 140 + .5 * s) / 26), 0, 1) * (.4 + .8 * N[1](X - DX / 40 * s, Y + 2 * t)) * step(0, 5, s) * fades(t, 22); p.light(ramp(dust, (0, "000000"), (.5, "604018"), (1, "c8a060")))
    for k, (a, b, c, e, f) in enumerate(parts(11, 5)):              # spikes break out of the ground
        q = s - 2.2 * k; x = CX + (-42, 38, -16, 20, 1)[k] + shake; h = (74, 82, 98, 92, 124)[k] * step(0, 6, q) * (1 - step(26, 36, t)); w = (15, 16, 17, 16, 21)[k]
        if h < 4: continue
        top = 156 - h; lean = (-14, 14, -7, 8, 2)[k] * (156 - Y) / 100; g = np.clip((Y - top) / h, 0, 1); half = w * g ** .8; u = X - x - lean; m = ((abs(u) < half) & (Y > top) & (Y < 156)).astype(float); shade = .5 + .5 * N[2](X * 1.4 + 31 * k, Y * .8)
        col = np.where((u < half * (-.25 + .5 * (N[3](X, Y * 2) - .5)))[..., None], np.array((.80, .60, .34)), np.array((.42, .26, .13))) * (.72 + .45 * shade)[..., None]; rim = (abs(u) > half - 1.6) & (m > 0); p.solid(np.where(rim[..., None], np.array((.16, .09, .05)), col), m)
    for a, b, c, e, f in parts(12, 11):                             # stones fly
        q = s - 4 * e; x, y = CX + (a - .5) * 70 + (a - .5) * 6.5 * q, 128 - (4 + 4.5 * b) * q + .24 * q * q; r = 3 + 4.5 * c
        if 0 < q < 36 and t < LENGTH - 5: g = np.arctan2(Y - y, X - x) + f * 6 + q * .2; edge = r * (.92 + .08 * np.cos(3 * g) + .05 * np.cos(5 * g + 1)); d = np.hypot(X - x, Y - y); m = (d < edge).astype(float); col = np.where(((X - x) + (Y - y) < 0)[..., None], np.array((.74, .56, .34)), np.array((.36, .23, .12))); p.solid(np.where((d > edge - 1.3)[..., None], np.array((.16, .09, .05)), col), m)


def light(t, p):
    s = t - HIT; near = step(0, HIT, t); w = 3 + 5 * near if s < 0 else 40 * (1 - np.exp(-(s + 1) / 3)) * fades(t, 24) + 1
    beam = np.clip(1.2 - abs(DX) / w, 0, 1) * (Y < (170 * near if s < 0 else 170)) * fades(t); beam = beam * (.72 + .4 * N[1](X * 2, Y * .3 + 9 * t)); p.light(ramp(beam, (0, "000000"), (.35, "906010"), (.65, "ffd860"), (1, "fffff0")))
    if s < 0: return
    rays = np.clip(np.cos(A * 6 + t * .06) ** 12 * 1.3 + np.cos(A * 5 - t * .09) ** 20, 0, 1) * np.clip(1.15 - R / (22 + 6.5 * s), 0, 1) * np.clip(1.2 - s / 24, 0, 1); p.light(ramp(rays, (0, "000000"), (.5, "a87820"), (1, "fff8c0")))
    p.light(ramp(np.clip(1 - abs(R - 6 * s) / 6, 0, 1) * np.clip(1 - s / 16, 0, 1), (0, "000000"), (1, "ffe890"))); p.light(ramp(np.clip(1.3 - R / 26, 0, 1) * np.clip(1 - s / 20, 0, 1), (0, "000000"), (1, "ffffff")))
    for a, b, c, e, f in parts(13, 18):                             # stars
        q = (s - 14 * e); x, y = CX - 54 + 108 * a, 20 + 124 * b - q * .8; g = np.sin(np.clip(q / 16, 0, 1) * np.pi) * (4 + 5 * c); u, v = abs(X - x), abs(Y - y)
        if g > .5: p.light(ramp(np.clip(1.25 - (u * v * 1.6 + (u + v) * .55) / g, 0, 1), (0, "000000"), (.5, "ffd050"), (1, "ffffff")))


def dark(t, p):
    s = t - HIT; pull = step(0, HIT, t); size = 30 * pull * (1 + .08 * np.sin(t)) if t < 24 else 30 + 0 * R; gone = step(25, 31, t); size = size * (1 - gone)
    n = N[1](A * 40.74, R * .8 + 5 * t); arms = np.clip(1.5 * np.sin(A * 3 + R / 9 + t * .55) - .45, 0, 1) * np.clip(1 - (R - 24) / (52 * pull + 1), 0, 1) * (R > 14) * (1 - gone); p.light(ramp(arms * (.6 + .6 * n), (0, "000000"), (.4, "380868"), (.75, "9030e0"), (1, "f0b0ff")))
    if t > 4 and gone < .95:
        edge = size * (.88 + .24 * n); p.solid(np.broadcast_to(np.array((.05, .0, .10)), (H, W, 3)), (R < edge).astype(float)); p.light(ramp(np.clip(1 - abs(R - edge) / 4.5, 0, 1), (0, "000000"), (.5, "6018b0"), (1, "e090ff")))
    q = t - 27
    if q >= 0:                                                      # and it bursts
        p.light(ramp(np.clip(1 - abs(R - 10 - 6.5 * q) / (9 - q * .3), 0, 1) * np.clip(1 - q / 15, 0, 1), (0, "000000"), (.5, "7020c0"), (1, "f8c8ff"))); p.light(ramp(np.clip(np.cos(A * 4 + 1) ** 16 + np.cos(A * 3.5) ** 24, 0, 1) * np.clip(1.1 - R / (20 + 9 * q), 0, 1) * np.clip(1 - q / 13, 0, 1), (0, "000000"), (1, "c070ff")))
    for a, b, c, e, f in parts(15, 20):                             # what it draws in
        q = (t * .045 + e) % 1; r = 92 * (1 - q) + 16; g = 6.28 * a + 3 * q
        if t < 26: p.light(ramp(np.clip(2 + c - np.hypot(X - CX - r * np.cos(g), Y - CY - r * np.sin(g) * .8), 0, 1) * step(0, 5, t) * step(0, .2, q), (0, "000000"), (1, "a050f0")))


def washes(name):                                                   # the scene: above 0 darker, below brighter. One soft flash, never a row of them
    out = np.zeros(128, "i1"); at = 27 if name == "dark" else HIT; peak = {"light": 8, "fire": 6, "water": 4, "wind": 3, "earth": 3, "dark": 4}[name]; low = 7 if name in ("dark", "light") else 4
    for t in range(LENGTH):
        v = low * step(0, 5, t) * (1 - step(LENGTH - 14, LENGTH - 2, t)); f = t - at
        if 0 <= f < 8: v = v * f / 8 - peak * (1 - f / 8)
        out[t] = round(float(v))
    return out


def noise(n, seed=0): return np.random.default_rng(seed).standard_normal(n)
def band(x, low, high):
    f = np.fft.rfft(x); k = np.fft.rfftfreq(len(x), 1 / RATE); f[(k < low) | (k > high)] = 0; y = np.fft.irfft(f, len(x)); return y / (abs(y).max() + 1e-9)
def sound(name):
    n = int(RATE * .82) // 16 * 16; t = np.arange(n) / RATE; hit = HIT / 59.7; after = np.clip(t - hit, 0, None); on = t >= hit; fall = lambda r: on * np.exp(-after * r); rise = np.clip(t / hit, 0, 1) ** 2 * ~on
    sweep = lambda a, b, r: np.sin(2 * np.pi * np.cumsum(b + (a - b) * np.exp(-after * r)) / RATE)
    if name == "fire": x = band(noise(n, 1), 60, 1800) * (rise * .5 + fall(3.6)) + band(noise(n, 2) * (np.random.default_rng(3).random(n) > .994), 900, 6000) * fall(2.4) * .6 + sweep(120, 45, 14) * fall(9) * .8
    if name == "water": x = band(noise(n, 4), 300, 5200) * (rise * .35 + fall(4.2) * (1 - np.exp(-after * 60))) + sum(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.4 * np.clip(t - d, 0, 1) * 6)) / RATE) * (t > d) * np.exp(-np.clip(t - d, 0, 1) * 30) * .3 for f, d in ((420, .22), (560, .31), (380, .40), (640, .47), (500, .56)))
    if name == "wind": x = sum(band(noise(n, 5 + k), 500 + 300 * k, 2600 + 700 * k) * np.exp(-((t - d) / .055) ** 2) for k, d in enumerate((.12, .22, .32, .42))) + band(noise(n, 9), 200, 1100) * np.sin(np.pi * np.clip(t / .8, 0, 1)) * .4
    if name == "earth": x = band(noise(n, 10), 25, 420) * (rise * .5 + fall(3.2)) * 1.1 + sweep(95, 34, 9) * fall(5) + band(noise(n, 11) * (np.random.default_rng(12).random(n) > .996), 200, 3000) * fall(2.6) * .7
    if name == "light": x = sum(np.sin(2 * np.pi * f * t + k) * fall(3.2 + .8 * k) * .4 / (1 + .5 * k) for k, f in enumerate((1046, 1318, 1568, 2093, 3136))) + band(noise(n, 13), 2500, 8500) * (rise * .5 + fall(7) * .5) + sweep(900, 220, 20) * fall(12) * .5
    if name == "dark": b = np.clip(t - 27 / 59.7, 0, None); go = t >= 27 / 59.7; x = np.sin(2 * np.pi * np.cumsum(150 - 95 * np.clip(t / .45, 0, 1) + 9 * np.sin(38 * t)) / RATE) * ~go * np.clip(t / .15, 0, 1) * .8 + band(noise(n, 14), 80, 700) * ~go * t * 1.2 + go * np.exp(-b * 7) * (np.sin(2 * np.pi * np.cumsum(38 + 90 * np.exp(-b * 16)) / RATE) + .8 * band(noise(n, 15), 40, 1500))
    x = x * np.clip((t[-1] - t) / .08, 0, 1); return np.rint(74 * np.tanh(1.3 * x / abs(x).max())).astype("i1").tobytes()


def make(job):
    sys.path.insert(0, os.path.join(HERE, "../gba")); import films
    films.FIELD = np.array((.30, .28, .26))                         # behind it here: a card, and black
    name, sheet = job; wash, out, before, looks = washes(name), [], None, []
    for t in range(0, LENGTH, 2):
        p = Picture(); globals()[name](t, p); data, seen, before = films.drawing(p.out(), int(wash[t]), before); out.append(data)
        if sheet and t % 4 == 0: looks.append(seen[:, 48:208])
    chunks = max((struct.unpack_from("<H", d, 2)[0] + 15) // 16 for d in out); head = struct.pack("<H2B", LENGTH, len(out), chunks) + wash.tobytes(); at, places = len(head) + 4 * len(out), []
    for d in out: places.append(at); at += len(d)
    if sheet:
        from PIL import Image
        looks += [np.zeros_like(looks[0])] * (12 - len(looks)); Image.fromarray((np.vstack([np.hstack(looks[:6]), np.hstack(looks[6:])]) * 255).astype("u1")).save(os.path.join(sheet, name + ".png"))
    return head + struct.pack(f"<{len(out)}I", *places) + b"".join(out)


def lay(rom):
    """-> ends of what it took; the six entries lie at AT"""
    data = lzma.decompress(open(os.path.join(HERE, "elements.xz"), "rb").read())
    if AT + len(data) > LIMIT or bytes(rom[AT:LIMIT]).strip(b"\0\xff"): raise SystemExit("The space for the elements is not free.")
    rom[AT:AT + len(data)] = data


if __name__ == "__main__":
    sheet = sys.argv[1] if len(sys.argv) > 1 else None
    if sheet: os.makedirs(sheet, exist_ok=True)
    with ProcessPoolExecutor(3) as pool: made = list(pool.map(make, [(n, sheet) for n in NAMES]))
    out = bytearray(12 * len(NAMES))
    for i, n in enumerate(NAMES):
        l = []
        for d in (made[i], sound(n)): out += bytes(-len(out) % 4); l.append(len(out)); out += d
        struct.pack_into("<3I", out, 12 * i, *l, len(out))
    open(os.path.join(HERE, "elements.xz"), "wb").write(lzma.compress(bytes(out), preset=9)); print(f"{len(out) >> 10} KB")
