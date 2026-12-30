"""The duel mats and card backs of looks.toml, as `Looks` in hack/looks.h, at a place of their own. Called by make_wwe.py."""
import os, struct, tomllib
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
AT, LIMIT = 0xDA0000, 0xDB0000                                      # hack/looks.h
TILES, COLOURS, DECK = 0x9AF6D4, 0x9AEE94, 32 * 448                 # the small back: upright, two turning, lying; the deck's, 448 tiles further; 16 tiles each
OLD = 7
EDGE, SIDE = (1, 2), (3, 8, 6)                                      # colours that keep their work: the line around the card; the deck's side
KEPT = (12, 13, 14, 15)                                             # white, two greys, black: other things on the screen use them


def grid(b, at): return [[b[at + 32 * (y // 8 * 4 + x // 8) + y % 8 * 4 + x % 8 // 2] >> 4 * (x & 1) & 15 for x in range(32)] for y in range(32)]
def tiles(g):
    b = bytearray(512)
    for y in range(32):
        for x in range(32): b[32 * (y // 8 * 4 + x // 8) + y % 8 * 4 + x % 8 // 2] |= g[y][x] << 4 * (x & 1)
    return bytes(b)
def colour(h): h = h if isinstance(h, str) else "%02x%02x%02x" % h; r, g, b = (int(h[i:i + 2], 16) >> 3 for i in (0, 2, 4)); return r | g << 5 | b << 10
def tint(c, k):                                                     # the six older backs: the game's own in other colours
    r, g, b = c & 31, c >> 5 & 31, c >> 10 & 31; l = (r * 2 + g * 3 + b) // 6 + r // 4; l5 = min(l, 31)
    return [(r, g, b), (b, g, r), (g, r, b), (r * 3 // 4, b, r), (l5, l5, l5), (r, g // 4, g // 3), (l5, l * 4 // 5, l // 5)][k]


def inner(g, deck):
    """Where the picture lies in one of the five views: {(x, y): (across, down)}, both from 0 to 1"""
    solid = lambda x, y: 0 <= x < 32 and 0 <= y < 32 and g[y][x]
    if deck: at = {(x, y) for x in range(8, 27) for y in range(2, 28)}
    else: at = {(x, y) for x in range(32) for y in range(32) if all(solid(x + i, y + j) for i in range(-2, 3) for j in range(-2, 3))}
    left, right = min(x for x, _ in at), max(x for x, _ in at); out = {}
    for x in range(left, right + 1):
        column = [y for X, y in at if X == x]; a, b = min(column), max(column)
        for y in column: out[x, y] = (x - left + .5) / (right - left + 1), (y - a + .5) / (b - a + 1)
    return out


def back(rom, b):
    """-> 16 colours, five times sixteen tiles"""
    im = Image.open(os.path.join(HERE, "looks", f"back_{b['picture']}.png")).convert("RGB")
    if im.size != (19, 27): raise SystemExit(f"{b['name']}: 19x27 pixels.")
    fixed = {struct.unpack_from("<H", rom, COLOURS + 2 * i)[0] & 0x7FFF: i for i in KEPT}
    palette = [struct.unpack_from("<H", rom, COLOURS + 2 * i)[0] for i in range(16)]
    light, shade = map(colour, b["edge"]); half = lambda c, n: (c & 31) * n // 8 | (c >> 5 & 31) * n // 8 << 5 | (c >> 10) * n // 8 << 10
    for i, c in zip(EDGE + SIDE, (light, shade, half(shade, 6), half(shade, 4), half(shade, 5))): palette[i] = c; fixed.setdefault(c, i)
    free = [i for i in range(1, 12) if i not in EDGE + SIDE]; spare = list(SIDE)
    count = sorted(im.getcolors(), reverse=True)
    for _, c in count:
        c = colour(c)
        if c in fixed: continue
        if free: i = free.pop(0); palette[i] = c; fixed[c] = i
        else:                                                       # the nearest there is
            far = lambda d: sum(w * ((c >> s & 31) - (d >> s & 31)) ** 2 for s, w in ((0, 3), (5, 4), (10, 2))); fixed[c] = fixed[min(list(fixed), key=far)]
    at = lambda u, v: fixed[colour(im.getpixel((min(18, int(u * 19)), min(26, int(v * 27)))))]
    out = b""
    for k in range(5):
        g = grid(rom, TILES + (512 * k if k < 4 else DECK))
        for (x, y), (u, v) in inner(g, k == 4).items(): g[y][x] = at(1 - v, u) if k == 3 else at(u, v)          # lying: its top is on the left
        out += tiles(g)
    return palette, out


def lay(rom, field, masters, quests, themed):
    t = tomllib.load(open(os.path.join(HERE, "looks.toml"), "rb"))
    if bytes(rom[AT:LIMIT]).strip(b"\0\xff"): raise SystemExit("The space for the looks is not free.")
    pool = bytearray(); head = 8 + 16 * len(t["mat"]) + 48 * (OLD + len(t["back"]))
    def put(b):
        while len(pool) % 4: pool.append(0)
        a = len(pool); pool.extend(b); return 0x8000000 + AT + head + a
    string = lambda s: put(s.encode("latin1") + b"\0")
    KIND = {"rank": 0, "pharaoh": 1, "master": 2, "quest": 3, "themed": 4, "champion": 5, "ladder": 6, "rival": 7}
    def by(l):
        (k, v), = l["by"].items()
        if (k == "master" and v >= masters) or (k == "quest" and v >= quests) or (k == "themed" and max(v) >= themed): raise SystemExit(f"{l['name']}: {k} {v} does not exist.")
        return struct.pack("<HH", KIND[k], sum(1 << i for i in v) if k == "themed" else int(v))
    out = struct.pack("<2I", len(t["mat"]), OLD + len(t["back"]))
    for m in t["mat"]: out += struct.pack("<3I", field("../looks/mat_" + m["picture"]), string(m["name"]), string(m["how"])) + by(m)
    old = [struct.unpack_from("<H", rom, COLOURS + 2 * i)[0] for i in range(16)]
    for k, n in enumerate(("Standard", "Sapphire", "Emerald", "Amethyst", "Silver", "Crimson", "Pharaoh's Gold")):
        p = [colour(tuple(v * 8 for v in tint(c, k))) if 0 < i < 12 else c for i, c in enumerate(old)]
        l = dict(name=n, by=dict(pharaoh=True) if k == 6 else dict(rank=k)); out += struct.pack("<16H3I", *p, 0, string(n), string("Win the Pharaoh's Challenge." if k == 6 else "A higher rank brings the next one.")) + by(l)
    for b in t["back"]: p, x = back(rom, b); out += struct.pack("<16H3I", *p, put(x), string(b["name"]), string(b["how"])) + by(b)
    assert len(out) == head and AT + head + len(pool) <= LIMIT
    rom[AT:AT + head + len(pool)] = out + pool
