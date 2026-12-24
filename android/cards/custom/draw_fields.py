"""Draws the fields behind the duel mat: 32x32 pixels whose edges fit together, 15 colours, in fields/.

Only needed to change a pattern; any 32x32 PNG with up to 15 colours can take a picture's place.
"""
import math
import random
from pathlib import Path

from PIL import Image

N = 32


def ramp(*stops):
    out = []
    for i in range(15):
        t = i / 14 * (len(stops) - 1)
        k = min(int(t), len(stops) - 2)
        out.append(tuple(int(a + (b - a) * (t - k)) for a, b in zip(stops[k], stops[k + 1])))
    return out


def noise(seed, f):
    r = random.Random(seed)
    waves = [(r.randint(-f, f), r.randint(-f, f), r.random() * 2 * math.pi) for _ in range(7)]
    return lambda x, y: sum(math.sin(2 * math.pi * (a * x + b * y) / N + p) for a, b, p in waves) / 7


def smooth(value, colours):
    """A picture from a function of the place, its values spread over the colours."""
    v = [value(x, y) for y in range(N) for x in range(N)]
    low, high = min(v), max(v)
    return [colours[min(14, int(15 * (q - low) / (high - low)))] for q in v]


a, b, c = noise(3, 2), noise(9, 3), noise(5, 4)
near = lambda q: min(q % N, N - q % N)
far = lambda x, y: math.hypot(near(x - 16), near(y - 16))


def kaibacorp(x, y):
    line = min(near(x), abs(x - 16)) == 0 or min(near(y), abs(y - 16)) == 0
    joint = min(near(x), abs(x - 16)) <= 1 and min(near(y), abs(y - 16)) <= 1
    return 14 if joint else 11 if line else 2 + ((x % 16) + (y % 16)) // 7 + (1 if (x + y) % 16 == 8 else 0)


def dark_magic(x, y):
    d = far(x, y)
    angle = math.atan2(((y - 16 + 16) % N) - 16, ((x - 16 + 16) % N) - 16)
    ring = max(0, 1 - abs(d - 13)) + max(0, 1 - abs(d - 9.5))
    star = max(max(0, 1 - 1.1 * abs(d * math.cos(angle - k * math.pi / 3 - math.pi / 6) - 4.7)) for k in range(6)) if d < 10 else 0
    return 1.1 * max(ring, star) + 0.35 * a(x, y)


def stadium(x, y):
    row, seat = y // 8, (x + (y // 8 % 2) * 4) % 8
    if y % 8 >= 6:
        return 1 if y % 8 == 6 else 4                           # the edge of the row
    r = random.Random(row * 37 + (x + (row % 2) * 4) % N // 8 * 101)
    light = r.random() < 0.3
    body = 2 <= seat <= 5 and y % 8 >= 3 or 3 <= seat <= 4 and y % 8 >= 1
    return (14 if light and y % 8 < 3 else 6 + r.randrange(4)) if body else 0


def egypt():
    stone = [[None] * N for _ in range(N)]
    ankh = ["...###...", "..#...#..", "..#...#..", "...#.#...", "....#....", ".#######.", "....#....", "....#....", "....#....", "....#...."]
    eye = ["...######...", ".##......##.", "#...###....#", "#...###...##", ".##.###.##..", "...####.....", "...#..#.....", "..#....##...", "........#..."]
    r = random.Random(4)
    for y in range(N):
        for x in range(N):
            shift = 0 if y < 16 else 8
            u, v = (x + shift) % 16, y % 16
            stone[y][x] = 3 if u == 0 or v == 0 else 11 if u == 1 or v == 1 else 5 if u == 15 or v == 15 else 7 + r.randrange(3)
    for art, left, top in ((ankh, 4, 3), (eye, 18, 4), (eye, 26, 20), (ankh, 12, 19)):
        for y, line in enumerate(art):
            for x, p in enumerate(line):
                if p == "#":
                    stone[(top + y) % N][(left + x) % N] = 1
                    if stone[(top + y + 1) % N][(left + x + 1) % N] > 5:
                        stone[(top + y + 1) % N][(left + x + 1) % N] = 12
    return stone


def main():
    here = Path(__file__).parent / "fields"
    here.mkdir(exist_ok=True)
    stone, sand = egypt(), ramp((72, 40, 16), (176, 120, 48), (240, 208, 128))
    steel, lamps = ramp((8, 16, 40), (40, 72, 120), (136, 232, 255)), ramp((16, 12, 40), (96, 56, 104), (255, 224, 112))
    flat = lambda f, colours: [colours[f(x, y)] for y in range(N) for x in range(N)]
    pictures = {
        "kaibacorp": flat(lambda x, y: min(14, kaibacorp(x, y)), steel),
        "egypt": [sand[stone[y][x]] for y in range(N) for x in range(N)],
        "dark_magic": smooth(dark_magic, ramp((16, 0, 40), (72, 24, 128), (216, 152, 255))),
        "forest": smooth(lambda x, y: b(x, y) + .6 * c(x, y), ramp((8, 24, 8), (32, 88, 32), (136, 176, 64))),
        "ocean": smooth(lambda x, y: math.sin(2 * math.pi * (y * 2 + 3 * math.sin(2 * math.pi * x / N)) / N) + .6 * a(x, y), ramp((0, 24, 72), (16, 88, 152), (120, 216, 232))),
        "volcano": smooth(lambda x, y: -abs(a(x, y) + .5 * b(x, y)) ** .5, ramp((20, 8, 8), (120, 20, 8), (255, 200, 60))),
        "stadium": flat(stadium, lamps),
        "convergence": smooth(lambda x, y: max(-abs(far(x, y) - r) for r in (4, 10)) - .8 * min(abs(near(x) - near(y)), 4) + .4 * a(x, y), ramp((8, 0, 8), (104, 8, 32), (248, 72, 80))),
    }
    for name, pixels in pictures.items():
        image = Image.new("RGB", (N, N))
        image.putdata(pixels)
        image.save(here / f"{name}.png")
        assert len(image.getcolors()) <= 15, name


if __name__ == "__main__":
    main()
