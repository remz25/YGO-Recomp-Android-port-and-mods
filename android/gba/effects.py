"""Pictures and sounds of the card animations for hack.c, made from nothing but numbers: the same shapes and formulas as ../native/card_effects.cpp.
All colours are light that is added to the game's picture, so black is nothing."""
import math, struct
import numpy as np

RATE = 16777216 / 798
FRAMES, WIDTH, HEIGHT, FOOT = 10, 32, 192, 176  # of the lightning: drawings, size, height of the point it hits


def noise(seed):                                # repeatable, -1..1; as in effect_draw.h
    m = 0xFFFFFFFF
    seed = (seed ^ 61) ^ (seed >> 16)
    seed = seed * 9 & m
    seed ^= seed >> 4
    seed = seed * 0x27D4EB2D & m
    seed ^= seed >> 15
    return (seed & 0xFFFF) / 32767.5 - 1


def line(shape, points, width):
    """How much of each pixel a line through `points` covers, 0-1."""
    y, x = np.mgrid[:shape[0], :shape[1]] + 0.5
    away = np.full(shape, 1e9)
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        dx, dy = bx - ax, by - ay
        u = np.clip(((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
        away = np.minimum(away, np.hypot(x - ax - u * dx, y - ay - u * dy))
    return np.clip(width / 2 + 0.5 - away, 0, 1)


def add(light, cover, colour, alpha):
    light += cover[..., None] * np.array(colour, float) * alpha / 255


def bolt(light, points, width, strength, seed):
    glow = 140, 180, 255
    for w, a in ((5, 45), (2.6, 110)):
        add(light, line(light.shape[:2], points, width * w), glow, a * strength)
    add(light, line(light.shape[:2], points, width), (255, 255, 255), 255 * strength)
    if width < 1.5: return
    for i in range(2, len(points) - 1, 2):      # branches, short enough for the sprite
        side = noise(seed + i * 57) * 13
        x, y = points[i]
        bolt(light, [(x, y), (x + side * 0.6, y + 6 + abs(side) * 0.3), (x + side, y + 9 + abs(side))], width * 0.42, strength * 0.8, seed + i * 101)


def tiles(index):
    """Rows of 32x64 or 32x32 sprites below each other -> 4 bits a pixel, tile after tile."""
    out = bytearray()
    for ty in range(0, index.shape[0], 8):
        for tx in range(0, index.shape[1], 8):
            t = index[ty:ty + 8, tx:tx + 8]
            out += (t[:, ::2] | t[:, 1::2] << 4).astype("u1").tobytes()
    return bytes(out)


def raigeki():
    """Palette; the drawings of the lightning, 96 tiles each; the ring, 16 tiles; a spark in four sizes, one tile each."""
    drawings = []
    for f in range(FRAMES):
        seed, light = 700 + 1009 * f, np.zeros((HEIGHT, WIDTH, 3))
        n = 13
        points = [(WIDTH / 2 + (0 if i == n - 1 else noise(seed + i * 31) * 8.5), FOOT * i / (n - 1)) for i in range(n)]
        bolt(light, points, 2.2, 1, seed)
        foot = [(WIDTH / 2, FOOT), (WIDTH / 2, FOOT)]
        size = 8.5 + 1.2 * noise(seed)
        y, x = np.mgrid[:HEIGHT, :WIDTH] + 0.5
        away = np.hypot(x - WIDTH / 2, y - FOOT)
        light += np.exp(-(away / size) ** 2)[..., None] * np.array((120, 150, 255.0)) * np.clip((15.5 - away) / 4, 0, 1)[..., None]
        add(light, line(light.shape[:2], foot, size), (255, 255, 255), 210)
        light *= np.clip(np.minimum(x, WIDTH - x) / 2, 0, 1)[..., None]                             # nothing is cut off at the sides
        drawings.append(np.minimum(light, 255))
    pixels = np.concatenate(drawings).reshape(-1, 3)
    lit = pixels[pixels.sum(1) > 40]
    ramp = np.quantile(lit.sum(1), np.linspace(0, 1, 12))                                           # twelve lights from dark blue to white
    chosen = np.array([lit[np.abs(lit.sum(1) - v).argsort()[:200]].mean(0) for v in ramp])
    for _ in range(12):
        near = ((lit[:, None] - chosen[None]) ** 2).sum(-1).argmin(1)
        chosen = np.array([lit[near == k].mean(0) if (near == k).any() else chosen[k] for k in range(12)])
    colours = np.vstack([np.zeros(3), chosen, (110, 125, 160), (255, 235, 150), (150, 130, 60)])     # 13 the ring, 14 and 15 sparks
    look = np.vstack([np.zeros(3), chosen])
    index = [((d.reshape(-1, 1, 3) - look[None]) ** 2).sum(-1).argmin(1).reshape(HEIGHT, WIDTH) for d in drawings]
    y, x = np.mgrid[:32, :32] + 0.5
    ring = np.where(np.abs(np.hypot(x - 16, y - 16) - 14.4) < 0.75, 13, 0)
    y, x = np.mgrid[:8, :8] + 0.5
    away = np.hypot(x - 4, y - 4)
    sparks = [np.where(away < r * 0.75, 14, np.where(away < r, 15, 0)) for r in (2.3, 1.8, 1.3, 0.8)]
    c = np.rint(colours * 31 / 255).astype(int)
    return struct.pack("<16H", *(c[:, 0] | c[:, 1] << 5 | c[:, 2] << 10)) + b"".join(tiles(i) for i in index) + tiles(ring) + b"".join(tiles(s) for s in sparks)


def thunder(seconds=1.12, loudness=34):
    low = mid = 0.0
    out = []
    n = int(seconds * RATE / 16) * 16
    for i in range(n):
        t, white = i / RATE, noise(i + 77)
        low += (white - low) * 0.018            # the app's filters, for our lower rate
        mid += (white - mid) * 0.23
        v = white * math.exp(-t * 26) * 0.55 + mid * math.exp(-t * 9) * 0.75 + low * 5 * math.exp(-t * 2.9) * (0.8 + 0.2 * math.sin(t * 47))
        out.append(v * min(1, (n - i) / (RATE / 10)))
    out = np.array(out)
    out *= loudness / out[:int(RATE / 4)].std()
    return np.rint(110 * np.tanh(out / 110)).astype("i1").tobytes()                                  # the loudest moments are bent, not cut


if __name__ == "__main__":                      # a look at the drawings
    import sys
    from PIL import Image
    data = raigeki()
    colours = [(c & 31) << 3 | 0 for c in struct.unpack_from("<16H", data)]
    rgb = np.array([[(c >> s & 31) * 255 // 31 for s in (0, 5, 10)] for c in struct.unpack_from("<16H", data)], "u1")
    sheet = Image.new("RGB", (FRAMES * 34 + 40, HEIGHT))
    for f in range(FRAMES + 1):
        rows, at = (24, 32 + f * 96 * 32) if f < FRAMES else (4, 32 + FRAMES * 96 * 32)
        t = np.frombuffer(data, "u1", rows * 128, at).reshape(rows, 4, 8, 4)
        img = np.stack([t & 15, t >> 4], -1).reshape(rows, 4, 8, 8).transpose(0, 2, 1, 3).reshape(rows * 8, 32)
        sheet.paste(Image.fromarray(rgb[img]), (f * 34, 0))
    sheet.resize((sheet.width * 3, sheet.height * 3), 0).save(sys.argv[1])
