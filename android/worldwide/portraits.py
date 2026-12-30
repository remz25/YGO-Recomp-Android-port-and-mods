"""New people for the dialogues: portraits/*.png, 160x96, magenta = nothing there. Called by make_wwe.py.
A person of the game (table 0x2292F0, 39 of them, no check of the number): background (tiles, map, 112 colours), sprite (128x128 pixels in 256 colours, as the hardware lays them,
128 colours), its pieces, flags. The table is laid down anew, longer; the game's own pictures stay where they are."""
import os, struct
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
AT, LIMIT, TABLE, USES, OWN = 0xDB0000, 0xDE0000, 0x2292F0, (0x1258, 0x16F8), 39
W, H, X, Y = 160, 96, 40, 0
# (x, y, wide, high) of the picture -> place in the sheet of 128x128; and shape and size of the hardware
PIECES = [(0, 0, 64, 64, 0, 0), (64, 0, 64, 64, 64, 0), (0, 64, 64, 32, 0, 64), (64, 64, 64, 32, 64, 64), (128, 0, 32, 32, 0, 96), (128, 32, 32, 32, 32, 96), (128, 64, 32, 32, 64, 96)]
SHAPE = {(64, 64): (0, 3), (64, 32): (1, 3), (32, 32): (0, 2)}
MIDDLE = 48, 47                                                     # twice the middle of that card: the point round which its halves are alike
CARD, CARD_AT = 18, (28, 68)                                         # whose card he holds (Bakura's), and where its middle is in our picture
PEOPLE = [("rival_1", 2), ("rival_2", 2), ("rival_3", 2), *(("seven_" + n, 2) for n in ("dark", "earth", "light", "water", "wind", "fire", "leader")), ("jaden", 2)]            # and whose background they stand before


def picture(name):                                                  # own/ is not in the repository: what the player has put there themselves; without it a shape with a question mark
    own = os.path.join(HERE, "portraits", "own", name + ".png")
    return Image.open(own if os.path.exists(own) else os.path.join(HERE, "portraits", name + ".png")).convert("RGB")


def card(rom):
    """The card in Bakura's hand, out of the player's own ROM -> {(x, y) from its middle: colour}. What his fingers hide is taken from the other half: a card's back looks the same upside down."""
    from PIL import ImageDraw
    u32 = lambda a: struct.unpack_from("<I", rom, a & 0x1FFFFFF)[0]; u16 = lambda a: struct.unpack_from("<H", rom, a & 0x1FFFFFF)[0]
    who = u32(TABLE + 4 * CARD); sheet, colours, frame = u32(who + 12) & 0x1FFFFFF, u32(who + 16), u32(u32(u32(who + 20)) + 4); count = u32(u32(u32(who + 20))) >> 8 & 255; out = {}
    size = {(0, 0): (8, 8), (0, 1): (16, 16), (0, 2): (32, 32), (0, 3): (64, 64), (1, 0): (16, 8), (1, 1): (32, 8), (1, 2): (32, 16), (1, 3): (64, 32), (2, 0): (8, 16), (2, 1): (8, 32), (2, 2): (16, 32), (2, 3): (32, 64)}
    for i in range(count - 1, -1, -1):
        a, b, t = (u16(frame + 8 * i + 2 * k) for k in range(3)); w, h = size[a >> 14, b >> 14]; t &= 1023
        for y in range(h):
            for x in range(w):
                v = rom[sheet + ((t // 32 + y // 8) * 32 + t % 32 + x // 8 * 2) * 32 + y % 8 * 8 + x % 8]
                if v: out[(b & 511) + x, (a & 255) + y] = u16(colours + 2 * (v & 127))
    X0, Y0 = 90, 40; area = lambda l: (lambda im: (ImageDraw.Draw(im).polygon(l, 1), im)[1])(Image.new("L", (60, 60), 0))
    whole, hidden = area([(9, 11), (31, 5), (40, 36), (17, 41)]), area([(22, 21), (31, 21), (31, 28), (27, 42), (13, 43), (14, 35), (18, 28)])
    seen = {(x, y): out[X0 + x, Y0 + y] for x in range(60) for y in range(60) if whole.getpixel((x, y)) and not hidden.getpixel((x, y)) and (X0 + x, Y0 + y) in out}
    light = lambda c: (c & 31, c >> 5 & 31, c >> 10 & 31)
    mx, my = MIDDLE; dark = min(seen.values(), key=lambda c: sum(light(c))); done = {}
    for x in range(60):
        for y in range(60):
            for k in ((x, y), (mx - x, my - y)):
                if k in seen: done[x - mx // 2, y - my // 2] = seen[k]; break
            else:
                if whole.getpixel((x, y)): done[x - mx // 2, y - my // 2] = dark                  # the middle, which his fingertips hide in both halves
    done = {k: c for k, c in done.items() if light(c)[2] < 14 and light(c)[1] < 24}                 # no hair, skin or shirt from beside it
    for x in (min(k[0] for k in done), max(k[0] for k in done)): done = {k: c for k, c in done.items() if k[0] != x}               # the tips of two corners, half hair
    for x, y in list(done):                                         # the dark red line that goes round it
        for k in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if k not in done and light(done[x, y])[1] > 10: done[k] = 0x046F
    return done


def lay(rom):
    """-> name -> number for the dialogues"""
    u32 = lambda a: struct.unpack_from("<I", rom, a & 0x1FFFFFF)[0]
    if bytes(rom[AT:LIMIT]).strip(b"\0\xff"): raise SystemExit("The space for the portraits is not free.")
    out = bytearray()
    def put(b):
        while len(out) % 4: out.append(0)
        a = 0x8000000 + AT + len(out); out.extend(b); return a
    held = card(rom); people = [u32(TABLE + 4 * k) for k in range(OWN)]
    pieces = put(b"".join(struct.pack("<4H", 0x2000 | (Y + y) & 255 | SHAPE[w, h][0] << 14, X + x | SHAPE[w, h][1] << 14, sy // 8 * 32 + sx // 8 * 2, 0) for x, y, w, h, sx, sy in PIECES))
    layout = put(struct.pack("<2I", put(struct.pack("<4I", len(PIECES) << 8 | 1, pieces, 0, 0)), 0))
    for name, place in PEOPLE:
        im = picture(name); word = lambda c: c[0] >> 3 | c[1] >> 3 << 5 | c[2] >> 3 << 10
        if im.size != (W, H): raise SystemExit(f"{name}: {W}x{H} pixels.")
        for (x, y), c in held.items() if name.startswith("rival") else ():                              # behind the hand
            x += CARD_AT[0]; y += CARD_AT[1]
            if 0 <= x < W and 0 <= y < H and word(im.getpixel((x, y))) == 0x7C1F: im.putpixel((x, y), tuple((c >> k & 31) << 3 for k in (0, 5, 10)))
        colours = sorted({word(c) for _, c in im.getcolors(99999)} - {0x7C1F})
        if len(colours) > 127: raise SystemExit(f"{name}: {len(colours)} colours; 127 at most.")
        sheet = bytearray(0x4000)
        for x, y, w, h, sx, sy in PIECES:
            for j in range(h):
                for i in range(w):
                    c = word(im.getpixel((x + i, y + j))); a, b = sx + i, sy + j
                    if c != 0x7C1F: sheet[64 * (b // 8 * 16 + a // 8) + b % 8 * 8 + a % 8] = 1 + colours.index(c)
        scene = [u32(people[place] + 4 * k) for k in range(3)]
        people.append(put(struct.pack("<7I", *scene, put(bytes(sheet)), put(struct.pack("<128H", 0, *colours, *[0] * (127 - len(colours)))), layout, 1)))
    table = put(struct.pack(f"<{len(people)}I", *people))
    for a in USES:
        if u32(a) != 0x8000000 + TABLE: raise SystemExit("portraits: not the game's own")
        struct.pack_into("<I", rom, a, table)
    if AT + len(out) > LIMIT: raise SystemExit("portraits: too much")
    rom[AT:AT + len(out)] = out
    return {name: OWN + i for i, (name, _) in enumerate(PEOPLE)}


FACES = {"seven_dark": (72, 40, 104), "seven_earth": (176, 104, 40), "seven_light": (248, 208, 72), "seven_water": (56, 136, 216), "seven_wind": (72, 176, 88), "seven_fire": (232, 88, 40), "seven_leader": (120, 128, 144), "jaden": (200, 72, 56)}
def face(name):
    """32x32 for the map, as the game shows its duelists there: a white frame with round corners, a colour behind the head. -> 16 colours, 16 tiles row by row"""
    im = picture(name); back = FACES[name]
    solid = [(x, y) for y in range(20) for x in range(W) if im.getpixel((x, y)) != (255, 0, 255) and im.getpixel((x, y))[:2] != (248, 0)]
    mid = (min(x for x, _ in solid) + max(x for x, _ in solid)) // 2; top = min(y for _, y in solid)
    size = 58; crop = Image.new("RGB", (size, size), back)
    for y in range(size):
        for x in range(size):
            a, b = mid - size // 2 + x, top - 2 + y
            if 0 <= a < W and 0 <= b < H:
                c = im.getpixel((a, b))
                if not (c[0] > 240 and c[1] < 8 and c[2] > 240): crop.putpixel((x, y), c)
    small = crop.resize((28, 28), Image.LANCZOS).quantize(13, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    word = lambda c: c[0] >> 3 | c[1] >> 3 << 5 | c[2] >> 3 << 10
    pixel = {}
    for y in range(32):
        for x in range(32):
            i, j = min(x, 31 - x), min(y, 31 - y); d = min(i, j); corner = i + j
            if corner < 2: continue                                 # nothing there
            pixel[x, y] = 0 if d == 0 or corner == 2 else 0x7FFF if d == 1 or corner <= 4 else word(small.getpixel((x - 2, y - 2)))
    colours = [0x7FFF, 0] + sorted(set(pixel.values()) - {0x7FFF, 0})
    if len(colours) > 15: raise SystemExit(f"{name}: too many colours for the map.")
    out = bytearray(32 + 512); struct.pack_into(f"<{len(colours)}H", out, 2, *colours)
    for (x, y), c in pixel.items():
        at = 32 + 32 * (y // 8 * 4 + x // 8) + y % 8 * 4 + x % 8 // 2; out[at] |= (1 + colours.index(c)) << (4 * (x & 1))
    return bytes(out)
