"""Draws the bosses' fields behind the duel mat, as custom/draw_fields.py does: 32x32 pixels whose edges fit together, 15 colours, in fields/."""
import math
import random
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parent / "custom")]
from draw_fields import N, far, near, noise, ramp, smooth  # noqa: E402

a, b, c = noise(21, 2), noise(27, 3), noise(33, 4)


def archive():
    """Two shelves of old books, some of them chained."""
    colours = ramp((16, 10, 8), (96, 56, 32), (232, 200, 136))
    r, out = random.Random(8), [[0] * N for _ in range(N)]
    for shelf in (0, 16):
        for x in range(N):
            out[shelf + 13][x], out[shelf + 14][x], out[shelf + 15][x] = 8, 6, 3
        x = 0
        while x < N:
            wide = min(r.choice((3, 4, 5)), N - x)
            top, base = r.randrange(1, 5), r.randrange(3, 9)
            for u in range(wide):
                for y in range(top, 13):
                    shade = base + (2 if u == 0 else -2 if u == wide - 1 else 0)
                    out[shelf + y][x + u] = 12 if y in (top + 2, 10) and 0 < u < wide - 1 else max(1, shade)
            x += wide
    for x in range(N):                                          # the chain
        y = 8 + round(3 * math.sin(2 * math.pi * x / N))
        out[y][x] = 14 if x % 4 < 2 else 10
    return [colours[p] for row in out for p in row]


def insects(x, y):
    """A web in the leaves."""
    d, angle = far(x, y), math.atan2(((y - 16 + 16) % N) - 16, ((x - 16 + 16) % N) - 16)
    ray = max(0, 1 - d * abs(math.sin(4 * angle)) / 3.2) if d > 1 else 1
    ring = max(max(0, 1 - abs(d * (1 + .07 * math.cos(8 * angle)) - k)) for k in (4, 8, 12, 16))
    return 1.1 * max(ray, ring) + .55 * b(x, y) + .3 * c(x, y)


def sunken(x, y):
    """Light that falls through deep water."""
    light = math.sin(2 * math.pi * (x * 2 + y + 2 * math.sin(2 * math.pi * y / N)) / N)
    return max(0, light) ** 2 * 1.4 + .7 * a(x, y) + .3 * c(x, y)


def dragons(x, y):
    """Scales."""
    row = y // 8
    u, v = (x + (row % 2) * 8) % 16 - 7.5, y % 8
    d = math.hypot(u, (v - 1) * 1.15)
    if d <= 8:
        return 13 if d > 7 else 3 + (8 - d) * .8 + v * .35
    u = (x + (row % 2) * 8 + 8) % 16 - 7.5
    return 2 + v * .2


def shadow(x, y):
    """Smoke, with an eye in it."""
    u, v = ((x + 16) % N - 16), ((y + 16) % N - 16)
    lid = 6 * math.cos(math.pi * u / 26) if abs(u) < 13 else 0
    eye = max(0, 1.2 - abs(abs(v) - lid)) if lid else 0
    pupil = 1.4 if math.hypot(u, v) < 2.4 else max(0, 1 - abs(math.hypot(u, v) - 4.2)) if lid else 0
    return 1.5 * max(eye, pupil) + .8 * a(x, y) + .5 * b(x, y)


def main():
    scales = ramp((8, 12, 40), (64, 88, 160), (216, 232, 255))
    pictures = {
        "archive": archive(),
        "insects": smooth(insects, ramp((8, 20, 4), (48, 88, 16), (216, 224, 112))),
        "sunken": smooth(sunken, ramp((0, 8, 32), (0, 64, 112), (112, 232, 216))),
        "dragons": [scales[int(max(0, min(14, dragons(x, y))))] for y in range(N) for x in range(N)],
        "shadow": smooth(shadow, ramp((4, 0, 12), (56, 16, 88), (232, 96, 200))),
    }
    (HERE / "fields").mkdir(exist_ok=True)
    for name, pixels in pictures.items():
        image = Image.new("RGB", (N, N))
        image.putdata(pixels)
        image.save(HERE / "fields" / f"{name}.png")
        assert len(image.getcolors()) <= 15, name


if __name__ == "__main__":
    main()
