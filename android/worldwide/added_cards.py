"""Adds cards to the ROM: new card numbers behind the last one (1086). Nothing is replaced. Used by make_wwe.py.

The tables of the game lie back to back, so stats, IDs, names and palettes move to free space at the end of the ROM, and every reference to
them is changed; the pictures move behind the original 16 MB. There is room for PLACES cards.
The deck editor's lists hold exactly 1087 cards; they move to memory the game does not use.
"""
import os, struct, sys, tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
OLD, NEW = 1086, 0xC00000                                           # last card number of the game; where the tables go
STATS, NUMBERS, NUMBER_OF, PALETTES, PICTURES, PICTURE = 0x832B84, 0x833C80, 0x8355FC, 0x810C04, 0x3964E4, 4320
PLACES = 1280                                                       # numbers 0 to 1279
NEW_NUMBERS = NEW + 4 * PLACES                                      # 0xC01400: wwe.c and the tests know it
NEW_PALETTES = NEW_NUMBERS + 2 * PLACES
NEW_PICTURES = 0x1400000                                            # behind the animations
NAMES = [0x8365FC + 0x10FC0 * i for i in range(6)]
TEXTS = [(0x953AC0, 0x89C47C), (0x955AC0, 0x8B8FA8), (0x957AC0, 0x8CEB84), (0x959AC0, 0x8F11F0), (0x95BAC0, 0x9117D8), (0x95DAC0, 0x9339FC)]
CODE_END = 0x98000
ATTRIBUTES = dict(LIGHT=1, DARK=2, WATER=3, FIRE=4, EARTH=5, WIND=6, DIVINE=7)
TYPES = ["Dragon", "Zombie", "Fiend", "Pyro", "Sea Serpent", "Rock", "Machine", "Fish", "Dinosaur", "Insect", "Beast", "Beast-Warrior", "Plant", "Aqua", "Warrior",
         "Winged Beast", "Fairy", "Spellcaster", "Thunder", "Reptile"]
# Loops over all cards that must see the new ones: what is owned, and the deck editor. The others stay as they are on purpose: the prizes
# drawn at random from all cards (0x9D9C, 0x75944) and the computer's random decks (0x68FB0) must never bring a Convergence Monster.
FUSIONS = ("Cyber Twin Dragon", "Cyber End Dragon")               # ordinary Fusion Monsters; and the last ten of the HEROes
LAST_CARD = [0x76B18, 0x7B4D2, 0x7B5C6, 0x7B5E2, 0x7D9A0, 0x80208, 0x820EC, 0x83AF2, 0x83C56]


def literals(rom):
    """Every constant the code loads: value -> places in the ROM where it is stored, and those by the instruction that loads it."""
    where, by = {}, {}
    for at in range(0xC0, CODE_END, 2):
        h = rom[at] | rom[at + 1] << 8
        if h >> 11 == 9:
            p = (at + 4 & ~3) + (h & 255) * 4
            if p + 4 <= CODE_END:
                where.setdefault(struct.unpack_from("<I", rom, p)[0], set()).add(p); by[at] = p
    return where, by


def emblem(name):                                                   # for a picture that is not in the repository: a sign of our own, from the letters of the file's name
    from PIL import Image, ImageDraw
    image = Image.new("RGB", (72, 80)); d = ImageDraw.Draw(image); seed = sum(ord(c) * (i + 3) for i, c in enumerate(name)); tone = [90 + seed * k % 130 for k in (7, 13, 29)]
    for y in range(80): d.line((0, y, 71, y), tuple(t * (110 - y) // 150 for t in tone))
    for k in range(3 + seed % 4, 0, -1): r = 7 * k; d.regular_polygon((36, 40, r), 3 + (seed + k) % 5, seed * k % 90, fill=tuple(min(255, t + 18 * k) if k % 2 else t // 3 for t in tone))
    return image


def picture(path):                                                  # 72x80 pixels in 64 colours, 8x8 tiles, 6 bits a pixel
    from PIL import Image
    image = (Image.open(path) if os.path.exists(path) else emblem(os.path.basename(path))).convert("RGB")
    if image.size != (72, 80): image = image.resize((72, 80), Image.LANCZOS)
    image = image.quantize(64, dither=Image.Dither.NONE)
    c = (image.getpalette() + [0] * 192)[:192]
    pixels, bits, n = image.load(), 0, 0
    out = bytearray()
    for ty in range(10):
        for tx in range(9):
            bits = 0
            for i in range(64): bits |= pixels[tx * 8 + i % 8, ty * 8 + i // 8] << 6 * i
            out += bits.to_bytes(48, "little")
    return b"".join(struct.pack("<H", c[i] >> 3 | c[i + 1] >> 3 << 5 | c[i + 2] >> 3 << 10) for i in range(0, 192, 3)), bytes(out)


def add(rom, wanted):
    """wanted: convergence.toml, names of cards in ../cards/cards.toml or its own in the order of their new numbers, and the first ID. -> name to number"""
    source = {c["name"]: c for c in tomllib.load(open(os.path.join(HERE, "../cards/cards.toml"), "rb"))["card"] + wanted["card"]}
    spells = set(wanted["spells"])
    cards = [source[n] for n in wanted["cards"] + wanted["spells"] + wanted["two_material"] + wanted["others"] + wanted["gods"] + wanted["themed"] + wanted["last_god"] + wanted["traps"] + wanted["magician"] + wanted["kaiba"] + wanted["joey"] + wanted["mai"] + wanted["pegasus"] + wanted["marik"] + wanted["bakura"] + wanted["nameless"] + wanted["heroes"]]
    last = OLD + len(cards); ids = [wanted["first_id"] + i for i in range(len(cards) - len(wanted["heroes"]))] + [wanted["heroes_id"] + i for i in range(len(wanted["heroes"]))]
    assert max(ids) < 0x780 and len(set(ids)) == len(ids), "IDs"
    if last >= PLACES: sys.exit(f"There are {PLACES} places for cards.")
    rom.extend(bytes(0x2000000 - len(rom)))
    where, by = literals(rom)

    def constant(place, old, new):
        assert struct.unpack_from("<I", rom, place)[0] == old, hex(place)
        struct.pack_into("<I", rom, place, new & 0xFFFFFFFF)

    # ---- tables ----
    at = NEW
    def move(old, size, count=PLACES):                              # -> new place, with room for the new cards
        nonlocal at
        if bytes(rom[at:at + size * count]).strip(b"\0\xff"): sys.exit("The space for the tables is not free.")
        rom[at:at + size * (OLD + 1)] = rom[old:old + size * (OLD + 1)]
        places = where[0x8000000 + old]
        for p in places: constant(p, 0x8000000 + old, 0x8000000 + at)
        new = at; at = at + size * count + 15 & ~15
        return new
    stats, numbers, palettes = move(STATS, 4), move(NUMBERS, 2), move(PALETTES, 128)
    names = [move(n, 64) for n in NAMES]
    global ENGLISH; ENGLISH = names[0]
    tables, at = at, NEW_PICTURES
    move(PICTURES, PICTURE)
    at = tables
    assert (stats, numbers, palettes) == (NEW, NEW_NUMBERS, NEW_PALETTES)
    result = {}
    def write_text(n, text):
        nonlocal at
        words = text.encode("latin1") + b"\0"
        rom[at:at + len(words)] = words
        for table, base in TEXTS: struct.pack_into("<I", rom, table + 4 * n, at - base)
        at = at + len(words) + 3 & ~3
    for i, c in enumerate(cards):
        n, card_id = OLD + 1 + i, ids[i]
        assert struct.unpack_from("<H", rom, NUMBER_OF + 2 * card_id)[0] == 0, "This ID is taken."
        struct.pack_into("<H", rom, NUMBER_OF + 2 * card_id, n)
        struct.pack_into("<H", rom, numbers + 2 * n, card_id)
        if c["name"] in spells or c.get("spell") == "Field": word = 0x1640000                    # Field Spell Card
        elif c.get("spell") == "Continuous Trap": word = 0x21580000
        elif c["name"] in wanted["traps"] or c.get("spell") == "Trap": word = 0x21500000        # Trap Card: Normal
        elif "attribute" not in c: word = 0x1600000 | (4 if c["name"] in wanted["continuous"] else 5 if c.get("spell") == "Quick-Play" else 3 if c.get("spell") == "Equip" else 0) << 17      # Spell Card: Normal, Continuous, Quick-Play, Equip
        else:                                                       # monster: Fusion frame for the Convergence Monsters, else with or without an effect; a Divine-Beast: see hack/gods.c
            frame = (1 if "effect" in c else 0) if c["name"] in wanted["others"] + wanted["gods"] + wanted["last_god"] + wanted["magician"] + wanted["kaiba"] + wanted["joey"] + wanted["mai"] + wanted["pegasus"] + wanted["marik"] + wanted["bakura"] + wanted["nameless"] + wanted["heroes"][:-10] + [n for n in wanted["themed"] if n not in FUSIONS] else 2
            word = c["def"] // 10 | c["atk"] // 10 << 9 | frame << 18 | (20 if c["type"] == "Divine-Beast" else TYPES.index(c["type"]) + 1) << 20 | c["level"] << 25 | ATTRIBUTES[c["attribute"]] << 29
        struct.pack_into("<I", rom, stats + 4 * n, word)
        for t in names: rom[t + 64 * n:t + 64 * n + 64] = c["name"].encode("latin1").ljust(64, b"\0")
        palette, pixels = picture(os.path.join(HERE, "../cards/art", c["art"]))
        rom[palettes + 128 * n:palettes + 128 * n + 128] = palette
        rom[NEW_PICTURES + PICTURE * n:NEW_PICTURES + PICTURE * n + PICTURE] = pixels
        write_text(n, c["text"])
        result[c["name"]] = n
    for n in range(1, OLD + 1):                                     # cards of the game that get an effect
        c = bytes(rom[names[0] + 64 * n:names[0] + 64 * n + 64]).split(b"\0")[0].decode("latin1").strip()
        if c in wanted["effect_for"]:
            word = struct.unpack_from("<I", rom, stats + 4 * n)[0]
            assert word >> 18 & 3 == 0, c
            struct.pack_into("<I", rom, stats + 4 * n, word | 1 << 18); write_text(n, wanted["effect_for"][c])
    for p in LAST_CARD: constant(by[p], OLD, last)

    # ---- lists of the deck editor ----
    # Two sets of trunk, deck and side deck, u16 each; before: at 0x0201DE64, 1087 + 80 + 11 places. Now the trunk has 2048.
    lists, deck, side, step = 0x02028000, 0x1000, 0x10A0, 0x1200
    ROOM, COUNTS = 0x0201D820, 0x0201F0DC
    change = {0x93C: step, 0x644: lists - ROOM, 0xEC2: lists + deck - ROOM, 0xF62: lists + side - ROOM, 0x0201DE64: lists, 0x127A: COUNTS + 2 - lists, 0x1278: COUNTS - lists,
              0x91E: side}
    for base in (COUNTS, COUNTS + 12, COUNTS + 16):
        for old, new in ((0x0201DE64, lists), (0x0201E6E2, lists + deck), (0x0201E782, lists + side), (0x0201E7A0, lists + step)): change[old - base & 0xFFFFFFFF] = new - base
    done = set()
    for a, p in by.items():
        v = struct.unpack_from("<I", rom, p)[0]
        if (0x7B0CC <= a < 0x7C140 or 0x7F3C0 <= a < 0x7F9A4) and p not in done and v in change: constant(p, v, change[v]); done.add(p)
    assert len(done) == 72, len(done)
    return result, at
