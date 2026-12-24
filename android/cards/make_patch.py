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
# Where an effect's code is entered, the 8 bytes there that its own code repeats, and
# where in its code the effect-table routine starts (None = the card needs no table entry).
EFFECTS = {"arcane_suppression": (0x3E06C, bytes.fromhex("f0b54f464646c0b4"), None),
           "crimson_avenger": (0x2BFF0, bytes.fromhex("012132f0fbfb281c"), 0xE0),
           "abyssal_collector": (0x5EEB8, bytes.fromhex("70b5051c09041348"), 0x1C0),
           "guardian_of_the_last_light": (0x5ECE8, bytes.fromhex("f0b5051c0e1c104f"), 0x2C0)}
# The game's effect table: u32 Konami ID (sorted), then 5 routines, the first resolves the
# effect. Its length is fixed, so a new entry takes the place of one of these: cards that
# are not in this game and that no code mentions.
TABLE, RECORDS, RECORD = 0xC4313C, 742, 24
NOTHING = 0x0805EF15
SPARE = {0x1231, 0x1253, 0x1258, 0x12C5, 0x12CA, 0x12DA, 0x130F, 0x1316, 0x137C, 0x1397}

# Convergence Summoning, systems/convergence.s: where the game is made to enter it.
# (ROM offset, what is there, entry number); 4 bytes = pointer in a jump table, 8 = code.
SYSTEM = [(0x62DB0, bytes.fromhex("242f0608"), 0), (0x62BB4, bytes.fromhex("f42c0608"), 1),
          (0x307C8, bytes.fromhex("aa080308"), 2), (0x2FE30, bytes.fromhex("70b50004204a800b"), 3),
          (0x5C0EC, bytes.fromhex("00229046124a0120"), 4),
          (0x5E058, bytes.fromhex("002290461e4a0120"), 5),
          (0x3E9A0, bytes.fromhex("70b5041c06482288"), 6),
          (0x70FB8, bytes.fromhex("4246002a05d01948"), 7),
          (0x342E0, bytes.fromhex("0948007806286ddc"), 8)]
# The Convergence Monsters' own effects, systems/arrival.s: the same, and the entry of each effect.
ARRIVAL_SYSTEM = [(0x1C72C, bytes.fromhex("009f1f4839180420"), 0)]
ARRIVAL = {"arrival_destroy": 1, "arrival_recover": 2, "arrival_from_deck": 3, "arrival_return": 4,
           "arrival_life": 5}
MONSTERS_AT = struct.pack("<I", 0x4B1D4B1E)
# What Polymerization can make: u16 Konami IDs of the monster and its 2 (or 3) materials.
RECIPES = [(0xC42EF0, 59), (0xC430C8, 4)]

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
    return struct.pack("<I", card["def"] // 10 | card["atk"] // 10 << 9 | (2 if "materials" in card else "effect" in card) << 18 | TYPES[card["type"]] << 20
                       | card["level"] << 25 | ATTRIBUTES[card["attribute"]] << 29)


def effect(rom, card, konami_id, at):
    """The effect's code for ROM offset `at`, the jump to it, and its table routine or None."""
    hook, before, resolve = EFFECTS[card["effect"]]
    if rom[hook:hook + 8] != before:
        sys.exit(f"{card['name']}: the game's code is not as expected at {hook:#x}")
    code = (HERE / "effects" / f"{card['effect']}.bin").read_bytes()
    assert code.count(CARD_ID) == 1 and at % 4 == hook % 4 == 0
    code = code.replace(CARD_ID, struct.pack("<I", konami_id))
    return code, (hook, jump(ROM_BUS + at)), None if resolve is None else ROM_BUS + at + resolve | 1


def jump(at):
    return struct.pack("<HHI", 0x4B00, 0x4718, at | 1)                  # ldr r3, [pc]; bx r3


def materials_text(names):
    parts = [f"{names.count(n)} {n}" for n in dict.fromkeys(names)]
    return f"Select {' + '.join(parts)} monster{'s' if len(names) > 1 else ''} to Tribute. (B: cancel)"


def convergence(rom, monsters, at):
    """The code for ROM offset `at`, the records that make the game use it, and the effects' routines."""
    code, records, start = bytearray(), [], {}
    for name, hooks in (("convergence", SYSTEM), ("arrival", ARRIVAL_SYSTEM)):
        start[name] = at + len(code)
        code += (HERE / "systems" / f"{name}.bin").read_bytes()
        code += b"\0" * (-len(code) % 4)
        for hook, before, entry in hooks:
            if rom[hook:hook + len(before)] != before:
                sys.exit(f"Convergence: the game's code is not as expected at {hook:#x}")
            to = ROM_BUS + start[name] + 4 * entry
            records.append((hook, jump(to) if len(before) == 8 else struct.pack("<I", to)))
    assert code.count(MONSTERS_AT) >= 2 and at % 4 == 0
    code = code.replace(MONSTERS_AT, struct.pack("<I", ROM_BUS + at + len(code)))
    for konami_id, card in monsters:
        materials = card["materials"]
        if not 2 <= len(materials) <= 3:
            sys.exit(f"materials {materials}: name the Attributes of 2 or 3 monsters")
        text = materials_text(materials).encode("cp1252")
        assert len(text) < 88
        code += struct.pack("<HB3sBx88s", konami_id, len(materials), bytes(ATTRIBUTES[m] for m in materials),
                            ATTRIBUTES[card["attribute"]] if card.get("resonance") else 0, text)
    code += b"\0" * 4
    for first, count in RECIPES:                                        # not by Polymerization
        for recipe in range(first, first + 8 * count, 8):
            if struct.unpack_from("<H", rom, recipe)[0] in [m[0] for m in monsters]:
                records.append((recipe, b"\0\0"))
    return bytes(code), records, {konami_id: ROM_BUS + start["arrival"] + 4 * ARRIVAL[card["effect"]] | 1
                                  for konami_id, card in monsters if "effect" in card}


def effect_table(rom, resolves):
    """The effect table with new entries, {Konami ID: routine}, still sorted."""
    table = {u32(rom, at): rom[at:at + RECORD] for at in range(TABLE, TABLE + RECORDS * RECORD, RECORD)}
    present = {struct.unpack_from("<H", rom, KONAMI_IDS + 2 * i)[0] for i in range(CARDS)}
    for konami_id, routine in resolves.items():
        if konami_id in table:                                          # an entry that does nothing
            assert struct.unpack("<6I", table[konami_id])[1:] == (NOTHING, 0, 0, 0, 0)
        else:
            del table[min(SPARE & table.keys() - present, key=lambda k: abs(k - konami_id))]
        table[konami_id] = struct.pack("<6I", konami_id, routine, 0, 0, 0, 0)
    assert len(table) == RECORDS
    return b"".join(table[k] for k in sorted(table))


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

    monsters = []                                                   # Convergence Monsters
    records, free, used, resolves = [], bytearray(), set(), {}      # free = new data for the empty end of the ROM
    for card in tomllib.loads((HERE / "cards.toml").read_text("utf-8"))["card"]:
        i = index.get(card["replaces"])
        if i is None or i in used:
            sys.exit(f"{card['name']}: '{card['replaces']}' is not a card, or is already replaced")
        used.add(i)
        if u32(rom, STATS + 4 * i) >> 18 & 3 != (2 if "materials" in card else 0) or u32(rom, STATS + 4 * i) >> 29 == 0:
            sys.exit(f"{card['replaces']} is not a plain monster, or for a card with `materials` not a Fusion Monster")
        for table, base, text in ((NAME_TABLE, NAME_BASE, card["name"]),
                                  (TEXT_TABLE, TEXT_BASE, card["text"])):
            at = struct.pack("<I", FREE + len(free) - base)
            records.append((table + 4 * LANGUAGES * i, at * LANGUAGES))
            free += text.encode("cp1252") + b"\0"
            free += b"\0" * (-len(free) % 4)
        konami_id = struct.unpack_from("<H", rom, KONAMI_IDS + 2 * i)[0]
        if "materials" in card:
            monsters.append((konami_id, card))
        elif "effect" in card:
            code, hook, resolve = effect(rom, card, konami_id, FREE + len(free))
            if resolve:
                resolves[konami_id] = resolve
            free += code + b"\0" * (-len(code) % 4)
            records.append(hook)
        records.append((STATS + 4 * i, stats(card)))
        palette, pixels = picture(HERE / "art" / card["art"])
        records += [(PALETTES + 128 * i, palette), (PICTURES + PICTURE_SIZE * i, pixels)]
        print(f"No. {i + 1:4} {card['replaces']} -> {card['name']}")
    if monsters:
        code, hooks, routines = convergence(rom, monsters, FREE + len(free))
        free += code
        records += hooks
        resolves |= routines
    assert FREE + len(free) <= FREE_END and not any(rom[FREE:FREE + len(free)])
    records.append((FREE, bytes(free)))
    if resolves:
        new = effect_table(rom, resolves)
        for i in range(0, len(new), RECORD):                  # only the entries that change
            if new[i:i + RECORD] != rom[TABLE + i:TABLE + i + RECORD]:
                records.append((TABLE + i, new[i:i + RECORD]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(ips(records))
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
