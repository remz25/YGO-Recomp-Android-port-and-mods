#!/usr/bin/env python3
"""Turns cards.toml + art/*.png into an IPS card patch for the European ROM (BYWP).

    python3 make_patch.py path/to/your_rom.gba

The ROM is only read. The patch holds the new cards' own text, numbers and art.
Card count is fixed, so each new card takes the place (`replaces`) of an old one.
A card with an `effect` also gets effects/<effect>.bin, new code for the game.
"""
import hashlib, pathlib, struct, sys, tomllib
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "payload/mods/card-patches/BYWP/new-cards.ips"
SHA1 = "97a2e7cf6613538216dc807ae5ed92eaa4b9d7a8"

CARDS = 1138
LANGUAGES = 6                       # ja, en, de, fr, it, es
NAME_TABLE, NAME_BASE = 0x58ACF4, 0x56E00C      # u32 offsets [card][language]
TEXT_TABLE, TEXT_BASE = 0x65CF50, 0x5917A4
KONAMI_IDS = 0x99A66                 # u16 per card; the game's code knows cards by these
STATS = 0x663A04                    # u32: DEF/10:9 ATK/10:9 kind:2 type:5 level:4 attribute:3
PALETTES = 0x9A34C                  # 64 BGR555 colours per card
PICTURES = 0xBDC4C                  # 72x80, 8x8 tiles, 6 bits per pixel, LSB first
PICTURE_SIZE = 72 * 80 * 6 // 8
FREE, FREE_END = 0xC58600, 0x1000000

ROM_BUS, CARD_ID = 0x08000000, struct.pack("<I", 0x4B1D4B1D)
# Where an effect's code is entered, and the 8 bytes there that its own code repeats.
HOOKS = {"arcane_suppression": (0x3E06C, bytes.fromhex("f0b54f464646c0b4"))}

ATTRIBUTES = {n: i for i, n in enumerate("LIGHT DARK WATER FIRE EARTH WIND".split(), 1)}
TYPES = {n: i for i, n in enumerate(
    ["Dragon", "Zombie", "Fiend", "Pyro", "Sea Serpent", "Rock", "Machine", "Fish", "Dinosaur",
     "Insect", "Beast", "Beast-Warrior", "Plant", "Aqua", "Warrior", "Winged Beast", "Fairy",
     "Spellcaster", "Thunder", "Reptile"], 1)}


def u32(rom, at):
    return struct.unpack_from("<I", rom, at)[0]


def string(rom, at):
    return rom[at:rom.index(0, at)].decode("cp1252", "replace")


def card_name(rom, index):
    return string(rom, NAME_BASE + u32(rom, NAME_TABLE + 4 * (LANGUAGES * index + 1)))


def stats(card):
    for key in ("atk", "def"):
        if card[key] % 10 or not 0 <= card[key] <= 5110:
            sys.exit(f"{card['name']}: {key} must be a multiple of 10 up to 5110")
    if not 1 <= card["level"] <= 12:
        sys.exit(f"{card['name']}: level must be 1-12")
    return struct.pack("<I", card["def"] // 10 | card["atk"] // 10 << 9 | ("effect" in card) << 18 | TYPES[card["type"]] << 20
                       | card["level"] << 25 | ATTRIBUTES[card["attribute"]] << 29)


def effect(rom, card, index, at):
    """The effect's code for ROM offset `at`, and the jump to it."""
    hook, before = HOOKS[card["effect"]]
    if rom[hook:hook + 8] != before:
        sys.exit(f"{card['name']}: the game's code is not as expected at {hook:#x}")
    code = (HERE / "effects" / f"{card['effect']}.bin").read_bytes()
    assert code.count(CARD_ID) == 1 and at % 4 == hook % 4 == 0
    code = code.replace(CARD_ID, struct.pack("<I", struct.unpack_from("<H", rom, KONAMI_IDS + 2 * index)[0]))
    return code, (hook, struct.pack("<HHI", 0x4B00, 0x4718, ROM_BUS + at | 1))     # ldr r3, [pc]; bx r3


def picture(path):
    image = Image.open(path).convert("RGB")
    if image.size != (72, 80):
        image = image.resize((72, 80), Image.LANCZOS)
    image = image.quantize(64, dither=Image.Dither.NONE)
    rgb = (image.getpalette() + [0] * 192)[:192]
    palette = b"".join(struct.pack("<H", rgb[i] >> 3 | rgb[i + 1] >> 3 << 5 | rgb[i + 2] >> 3 << 10)
                       for i in range(0, 192, 3))
    pixels, bits = image.load(), 0
    order = ((tx * 8 + x, ty * 8 + y) for ty in range(10) for tx in range(9)
             for y in range(8) for x in range(8))
    for n, xy in enumerate(order):
        bits |= pixels[xy] << (6 * n)
    return palette, bits.to_bytes(PICTURE_SIZE, "little")


def ips(records):
    out = bytearray(b"PATCH")
    for at, data in sorted(records):
        assert at != 0x454F46 and 0 < len(data) < 0x10000      # "EOF" is the end marker
        out += at.to_bytes(3, "big") + len(data).to_bytes(2, "big") + data
    return bytes(out + b"EOF")


def main():
    rom = pathlib.Path(sys.argv[1]).read_bytes()
    if hashlib.sha1(rom).hexdigest() != SHA1:
        sys.exit("This is not the European ROM the card addresses were worked out for.")
    index = {}
    for i in range(CARDS):
        index.setdefault(card_name(rom, i), i)

    records, free, used = [], bytearray(), set()        # free = new data for the empty end of the ROM
    for card in tomllib.loads((HERE / "cards.toml").read_text("utf-8"))["card"]:
        i = index.get(card["replaces"])
        if i is None or i in used:
            sys.exit(f"{card['name']}: '{card['replaces']}' is not a card, or is already replaced")
        used.add(i)
        if u32(rom, STATS + 4 * i) >> 18 & 3 or u32(rom, STATS + 4 * i) >> 29 == 0:
            sys.exit(f"{card['replaces']} is not a plain monster; its effect would stay on the new card")
        for table, base, text in ((NAME_TABLE, NAME_BASE, card["name"]),
                                  (TEXT_TABLE, TEXT_BASE, card["text"])):
            at = struct.pack("<I", FREE + len(free) - base)
            records.append((table + 4 * LANGUAGES * i, at * LANGUAGES))
            free += text.encode("cp1252") + b"\0"
            free += b"\0" * (-len(free) % 4)
        if "effect" in card:
            code, jump = effect(rom, card, i, FREE + len(free))
            free += code + b"\0" * (-len(code) % 4)
            records.append(jump)
        records.append((STATS + 4 * i, stats(card)))
        palette, pixels = picture(HERE / "art" / card["art"])
        records += [(PALETTES + 128 * i, palette), (PICTURES + PICTURE_SIZE * i, pixels)]
        print(f"No. {i + 1:4} {card['replaces']} -> {card['name']}")
    assert FREE + len(free) <= FREE_END and not any(rom[FREE:FREE + len(free)])
    records.append((FREE, bytes(free)))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(ips(records))
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
