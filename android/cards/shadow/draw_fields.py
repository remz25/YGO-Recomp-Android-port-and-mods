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


def pixels(art, colours, ground):
    """A drawing in letters on the 32x32 ground, given as a function."""
    out = [ground(x, y) for y in range(N) for x in range(N)]
    for left, top, lines in art:
        for y, line in enumerate(lines):
            for x, p in enumerate(line):
                if p != ".":
                    out[(top + y) % N * N + (left + x) % N] = colours[p]
    return out


def toon():
    """Comic dots, stars and a grin."""
    star = ["....#....", "...#o#...", "...#o#...", "####o####", "#ooooooo#", ".#ooooo#.", "..#ooo#..", ".#oo#oo#.", ".#o#.#o#.", ".##...##."]
    face = ["..#####..", ".#ooooo#.", "#ow#o#wo#", "#ow#o#wo#", "#ooooooo#", "#orrrrro#", "#oorrroo#", ".#ooooo#.", "..#####.."]
    colours = {"#": (32, 12, 48), "o": (255, 224, 72), "w": (255, 255, 255), "r": (208, 32, 56)}
    dots = lambda x, y: (232, 104, 168) if (x % 8 - 3.5) ** 2 + (y % 8 - 3.5) ** 2 < 5 and (x // 8 + y // 8) % 2 else (184, 56, 136)
    return pixels([(3, 2, star), (19, 18, face)], colours, dots)


def wings(x, y):
    """Feathers, one row over the other."""
    row = y // 8
    u, v = (x + (row % 2) * 4) % 8 - 3.5, y % 8
    edge = abs(abs(u) - (3.6 - max(0, v - 4) * .9)) < .6
    return 12 if edge else 10 if abs(u) < 1 else 4 + v * .5 + (1 if (x + y) % 3 == 0 else 0)


def arena():
    """Flagstones, with two crossed swords in each."""
    out = []
    for y in range(N):
        for x in range(N):
            u, v = x % 16, y % 16
            shade = 2 if u == 0 or v == 0 else 9 if u == 1 or v == 1 else 7 - ((x * 7 + y * 13) % 5 == 0)
            if (x // 16 + y // 16) % 2 == 0 and 2 < u < 15 and 2 < v < 15:
                if u == v or u == 17 - v:
                    shade = 14 if v < 11 else 11
                elif v == 11 and u in (10, 12, 5, 7) or v == 12 and u in (13, 4) or v == 10 and u in (11, 6):
                    shade = 12
                elif u == v + 1 or u == 18 - v:
                    shade = 3
            out.append(shade)
    return out


def temple(x, y):
    """The sun with its rays, again and again."""
    u, v = (x + 16) % N - 16, (y + 16) % N - 16
    d, angle = math.hypot(u, v), math.atan2(v, u)
    if d < 5:
        return 14 if d < 3.6 else 9
    ray = math.cos(8 * angle) > .55 and d < 13
    return 11 - d * .3 if ray else 2 + b(x, y) * 1.5 if d < 15.5 else 5


def puzzle(x, y):
    """Golden bricks that make pyramids, with an eye."""
    inside = abs((x % 32) - 15.5) <= y / 2
    if not inside:
        return 1 + (a(x, y) + 1) * 1.2
    if abs(abs(x - 15.5) - y / 2) < 1:
        return 14
    u, v = x - 15.5, y - 21
    lid = 3.4 * math.cos(math.pi * u / 13) if abs(u) < 6 else -1
    if lid >= 0 and abs(v) <= lid + .6:
        return 14 if abs(abs(v) - lid) < .8 or math.hypot(u, v) < 1.8 else 2
    return 5 if y % 6 == 0 or (x + (y // 6 % 2) * 4) % 8 == 0 else 9 + (x + y // 2) % 2


def main():
    scales = ramp((8, 12, 40), (64, 88, 160), (216, 232, 255))
    pictures = {
        "archive": archive(),
        "insects": smooth(insects, ramp((8, 20, 4), (48, 88, 16), (216, 224, 112))),
        "sunken": smooth(sunken, ramp((0, 8, 32), (0, 64, 112), (112, 232, 216))),
        "dragons": [scales[int(max(0, min(14, dragons(x, y))))] for y in range(N) for x in range(N)],
        "shadow": smooth(shadow, ramp((4, 0, 12), (56, 16, 88), (232, 96, 200))),
    }
    steps = lambda f, colours: [colours[int(max(0, min(14, f(x, y))))] for y in range(N) for x in range(N)]
    stone = ramp((32, 24, 20), (128, 104, 72), (255, 236, 176))
    pictures |= {
        "toon": toon(),
        "wings": steps(wings, ramp((12, 48, 56), (72, 144, 144), (240, 255, 244))),
        "arena": [stone[p] for p in arena()],
        "temple": steps(temple, ramp((72, 32, 8), (184, 120, 32), (255, 248, 176))),
        "puzzle": steps(puzzle, ramp((16, 8, 40), (136, 88, 24), (255, 224, 104))),
    }
    (HERE / "fields").mkdir(exist_ok=True)
    for name, pixels in pictures.items():
        image = Image.new("RGB", (N, N))
        image.putdata(pixels)
        image.save(HERE / "fields" / f"{name}.png")
        assert len(image.getcolors()) <= 15, name


if __name__ == "__main__":
    main()
