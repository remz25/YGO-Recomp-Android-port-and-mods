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
# The Type Convergence bosses, bosses/bosses.bin: `effect = "type_boss"`. Its table: resolve, then these places
# (ROM offset, what is there, entry; is the place shared?). After the mark: what comes next there, the Konami IDs by Type.
BOSSES_AT, BOSSES_MARK = 0xD80000, struct.pack("<I", 0x4B1D4B2A)
BOSSES_SYSTEM = [(0x1C72C, bytes.fromhex("009f1f4839180420"), 1, 1), (0x2BFF0, bytes.fromhex("012132f0fbfb281c"), 2, 2),
                 (0x5ECE8, bytes.fromhex("f0b5051c0e1c104f"), 3, 3), (0x2F9A8, bytes.fromhex("40460028e8da0a48"), 4, None),
                 (0x1D6CC, bytes.fromhex("4844104900888842"), 5, None), (0x6523C, bytes.fromhex("0188074881420dd0"), 6, None),
                 (0x636F0, bytes.fromhex("4d310088884215d1"), 7, None), (0x62224, bytes.fromhex("f0b557464e464546"), 8, None)]
# Their frame, systems/frame.s, in the colours `convergence_frame` of cards.toml.
FRAME_SYSTEM = [(0x7BC10, bytes.fromhex("00040a49800b4018"), 0), (0x7BC64, bytes.fromhex("00040a49800b4018"), 1),
                (0x801FC, bytes.fromhex("00040a49800b4018"), 2), (0x95568, bytes.fromhex("1049424690004018"), 3),
                (0x2DA34, bytes.fromhex("00040749800b4018"), 4), (0x76F14, bytes.fromhex("b00040180168f820"), 5),
                (0x77114, bytes.fromhex("b80040180168f820"), 6)]
FRAME_AT = struct.pack("<I", 0x4B1D4B22)
FUSION_FRAME, FRAME_SIZE = 0x66CE60, 0x2698     # 8 bytes, 32 BGR555 colours, map and tiles
FRAME_KEEP = {0, 1, 27}                         # transparent, black, the gold line
# The Skull Servants, systems/servants.s: the Konami IDs it knows, their entries for the effect
# table, and where it is entered. Two of these places are shared; it goes on to the other code.
SERVANTS = {"servant_mouse": (0x11CA, 3), "servant_clown": (0x1008, 4), "servant_lord": (0x1021, None)}
SERVANT_SYSTEM = [(0x5EEB8, bytes.fromhex("70b5051c09041348"), 0, 0x4B1D4B20),
                  (0x1C72C, bytes.fromhex("009f1f4839180420"), 1, 0x4B1D4B21),
                  (0x6F92C, bytes.fromhex("0d4af378d9090d48"), 2, None)]
# Ritual Reawakening, systems/ritual.s: the Konami ID each card must have, and its entry for the effect table: resolve,
# target check, condition, cost, choose targets. A small number is an entry of ritual.s, a large one a routine of the game.
RITUAL = {"ritual_calling": (0x1304, (0x8041C99, 0, 0x803F97D, 0, 0)),                      # Reinforcement of the Army
          "sacrificial_offering": (0x1236, (0x80464CD, 0, 0x803F231, 0, 0x8052625)),       # Monster Reborn
          "ritual_recovery": (0x1233, (0x80420B5, 0, 0x803F97D, 0, 0x8052625)),            # The Warrior Returning Alive
          "ritual_field": (0x14D1, (0x8042BE1, 0, 0, 0, 0)),                               # any Field Spell
          "graveyard_rebirth": (0x1351, (2, 0, 3, 0, 0))}
RITUAL_SYSTEM = [(0x5B894, bytes.fromhex("1648174a12189246"), 0), (0x5B5AC, bytes.fromhex("f9180122012316f0"), 1),
                 (0x74DE4, bytes.fromhex("4068802189000840"), 4)]
RITUAL_OFF = [(0x17900, 0x14D1), (0x78BD0, 0x14D1)]     # what Array of Revealing Light did: two comparisons with its ID
# Toon Kingdom: a Field Spell in the place of Spiritual Energy Settle Machine. Its entry is that of the game's own Field Spells, its bonus
# stands in bosses/bosses.c. The number at `off` is what the End Phase looks for to demand a card for the old one.
TOON_KINGDOM = {"konami_id": 0x150E, "entry": (0x8042BE1, 0, 0, 0, 0), "stats": 0x1640000, "off": 0x68978}
# The Convergence Championship, systems/championship.s, with the draw of championship.toml.
CHAMPIONSHIP_DRAW, OPPONENTS, PLACES = struct.pack("<I", 0x4B1D4B23), 28, 7
CHAMPIONSHIP_MODE = struct.pack("<I", 0x4B1D4B24)
CHAMPIONSHIP_STRENGTHS = struct.pack("<I", 0x4B1D4B25)
CHAMPIONSHIP_LAUNCH = struct.pack("<I", 0x4B1D4B26)
# custom/custom.bin: the menu behind the options' last row, deck recipes and duel fields. Linked for this place (custom.ld).
CUSTOM_AT, CUSTOM_MODE = 0xD00000, struct.pack("<I", 0x4B1D4B28)
CUSTOM_SYSTEM = [(0x7A254, bytes.fromhex("5849a00040180368"), 2), (0x2743C, bytes.fromhex("0021221c69f068f9"), 4),
                 (0x7A3DC, bytes.fromhex("3249202208f0f2ff"), 5),
                 (0x8074C, bytes.fromhex("38bc9846a146aa46"), 6)]
STARTER_DECK = struct.pack("<I", 0x4B1D4B29)       # followed by 3 x 80 card numbers in custom.bin      # (routine, its bytes, entry)
# Shadow Encounters, shadow/shadow.bin with shadow/shadow.toml laid down behind it (shadow.c: Data). Its table is: mode, list, place, then
# these places (ROM offset, what is there, entry; is the place shared?). After the mark: what comes next there, and the menu of custom.c.
SHADOW_AT, SHADOW_DATA, SHADOW_MARK = 0xDA0000, 0xDA8000, struct.pack("<I", 0x4B1D4B2C)
SHADOW_SYSTEM = [(0xC42C18, bytes.fromhex("39f10208"), 3, None), (0xC42C2C, bytes(4), 4, None),
                 (0x8A0A0, bytes.fromhex("f0b50004040c0904"), 5, 1), (0x74798, bytes.fromhex("f0b54f464646c0b4"), 6, 2),
                 (0x855B4, bytes.fromhex("30b50f4d28794406"), 7, 3), (0x7C444, bytes.fromhex("600040180288002a"), 8, None),
                 (0x7C524, bytes.fromhex("0004000c002e09dd"), 9, None)]
SHADOW_BOSSES, SHADOW_LISTS = 16, (("signature", 1, 8), ("convergence", 0, 16), ("theme", 12, 60))
SHADOW_TEXT = {"name": 19, "call": 26, "title": 26, "place": 22, "pack": 22}       # most characters beside the portrait
PACKS, PACK_LISTS = 0xC4FF04, 19                # {u32 address, u16 number}; there 8 x {u32 address of Konami IDs, u32 count}
CHAMPIONSHIP_DECKS = struct.pack("<I", 0x4B1D4B27)
DECK_TABLE = 0xC483EC                           # by opponent: u32 address of the Konami IDs, u16 count, u32 notes
CHAMPIONSHIP_SYSTEM = [(0x74798, bytes.fromhex("f0b54f464646c0b4"), 16), (0x7CFF4, bytes.fromhex("0a480b4c0b494318"), 15), (0x876C4, bytes.fromhex("5b480021fbf79ef9"), 4), (0xC501E4, bytes.fromhex("c17d0808"), 5),
                       (0x87A84, bytes.fromhex("38bc9846a146aa46"), 6), (0x8A350, bytes.fromhex("70b50004040c0849"), 7),
                       (0x88F94, bytes.fromhex("151c2435161d2b78"), 8), (0x8AB20, bytes.fromhex("c00e01381c2800d9"), 9),
                       (0x8A788, bytes.fromhex("b100424aa8180818"), 10), (0x8AA30, bytes.fromhex("274db900274aa818"), 11),
                       (0x8A0A0, bytes.fromhex("f0b50004040c0904"), 12), (0x855B4, bytes.fromhex("30b50f4d28794406"), 13)]
# The computer's main phase, systems/ai.s; it needs to know the Championship's mode.
AI_MODE = struct.pack("<I", 0x4B1D4B28)
AI_SYSTEM = [(0x76860, bytes.fromhex("fcf748ff80460127"), 0), (0x74EE4, bytes.fromhex("f0b5474680b40124"), 1), (0x75BE0, bytes.fromhex("00271d4850440178"), 2),
             (0x494C8, bytes.fromhex("a578e807c00f0b4d"), 3)]
AI_SKIPS = [(0x75054, bytes.fromhex("0020"), 0x75076), (0x7508E, bytes.fromhex("3a49"), 0x750D8)]    # its two other reasons for Dark Hole
# The Spells the computer plays without special code. Entries of cards that do not exist make room for some it never played.
# Not every Spell can go in here: 7 Completed asks for ATK or DEF, and the computer never answers (the duel hangs).
AI_SPELLS = (0x8F6CF8, 54)
AI_LEARNS = [(AI_SPELLS, 0x1400, "Elegant Egotist"), (AI_SPELLS, 0x13FF, "Curse of the Masked Beast")]
# What Polymerization can make: u16 Konami IDs of the monster and its 2 (or 3) materials.
RECIPES = [(0xC42EF0, 59), (0xC430C8, 4)]

# balance.toml. The limits stand as ATK / 2 (they compare ATK / 10 * 5).
SEARCH_LIMITS = [(0x5BD54, ["Sangan"]), (0x5CB20, ["Giant Rat", "UFO Turtle", "Shining Angel", "Mother Grizzly",
                                                   "Flying Kamakiri #1", "Mystic Tomato"])]
# The monsters that fill up the opponents' decks, strong to weak: Level 5-6, and 4 or less.
SHARED_LISTS = [0xC47C70, 0xC47C7C]             # u32 address of the Konami IDs, u16 count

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


def material(name):
    """An Attribute, or a Type + 0x80."""
    return ATTRIBUTES.get(name) or 0x80 | TYPES[name]


def bosses(rom, monsters, others):
    """The Type bosses' module, its hooks and effect-table routines. `others` = the hooks so far."""
    code, records = (HERE / "bosses/bosses.bin").read_bytes(), {}
    entry = lambda i: u32(code, 4 * i)
    assert code.count(BOSSES_MARK) == 1
    at = code.index(BOSSES_MARK) + 4
    following, ids = bytearray(12), bytearray(44)
    for hook, before, number, shared in BOSSES_SYSTEM:
        if rom[hook:hook + 8] != before:
            sys.exit(f"Type bosses: the game's code is not as expected at {hook:#x}")
        if shared:
            following[4 * shared - 4:4 * shared] = struct.pack("<I", u32(others[hook], 4) | 1)
        records[hook] = jump(entry(number))
    for konami_id, card in monsters:
        t = TYPES[card["type"]]
        if card["materials"] != [card["type"]] * 2 or ids[2 * t] or ids[2 * t + 1]:
            sys.exit(f"{card['name']}: a Type boss needs 2 monsters of its own Type, and there is one for each Type")
        struct.pack_into("<H", ids, 2 * t, konami_id)
    code = code[:at] + bytes(following) + bytes(ids) + code[at + 56:]
    return code, records, {konami_id: entry(0) for konami_id, _ in monsters}


def materials_text(names):
    parts = [f"{names.count(n)} {n}" for n in dict.fromkeys(names)]
    return f"Select {' + '.join(parts)} monster{'s' if len(names) > 1 else ''} to Tribute. (B: cancel)"


def frame(rom, colours, at):
    """What FRAME in systems/frame.s describes, for ROM offset `at`. `colours`: dark to light."""
    stops = [tuple(bytes.fromhex(c[1:])) for c in colours]
    assert len(stops) == 4
    bgr = lambda c: c[0] >> 3 | c[1] >> 3 << 5 | c[2] >> 3 << 10
    old = struct.unpack_from("<32H", rom, FUSION_FRAME + 8)
    light = [30 * (c & 31) + 59 * (c >> 5 & 31) + 11 * (c >> 10 & 31) for c in old]
    used = [v for i, v in enumerate(light) if i not in FRAME_KEEP]
    new = []
    for i, c in enumerate(old):
        t = (light[i] - min(used)) / (max(used) - min(used)) * 3
        k = min(max(int(t), 0), 2)
        new.append(c if i in FRAME_KEEP else bgr([int(a + (b - a) * (t - k)) for a, b in zip(stops[k], stops[k + 1])]))
    # Black letters stand on the name bar: it gets the lightest colours. 144 tiles, then for each
    # its place (row << 8 | column) and number.
    tiles = bytearray(rom[FUSION_FRAME + 72:FUSION_FRAME + FRAME_SIZE])
    for k in range(144):
        place, tile = struct.unpack_from("<2H", tiles, 16 + 144 * 64 + 4 * k)
        for p in range(64):
            x, y = (place & 255) * 8 + p % 8, (place >> 8) * 8 + p // 8
            if 13 <= x < 92 and 9 <= y < 19:
                at_pixel = 8 + 64 * tile + p
                tiles[at_pixel] = 28 + min(3, max(0, (light[tiles[at_pixel]] - 1650) // 60))
    main, bright = bgr(stops[1]), bgr(stops[3])
    edge = bgr([(3 * a + b) // 4 for a, b in zip(stops[3], stops[2])])  # on the field one line of it is all that shows
    return (struct.pack("<7H2xI", main, bright, 0x2086, 0x566F, 0x6758, edge, bright, ROM_BUS + at + 20)
            + rom[FUSION_FRAME:FUSION_FRAME + 8] + struct.pack("<32H", *new)
            + tiles)


def servants(rom, at, others):
    """The code for ROM offset `at`, its hooks and its effect-table routines. `others` = the hooks so far."""
    code, records = (HERE / "systems/servants.bin").read_bytes(), {}
    for hook, before, entry, following in SERVANT_SYSTEM:
        if rom[hook:hook + 8] != before:
            sys.exit(f"Skull Servants: the game's code is not as expected at {hook:#x}")
        if following:
            mark = struct.pack("<I", following)
            assert code.count(mark) == 1
            code = code.replace(mark, others[hook][4:])
        records[hook] = jump(ROM_BUS + at + 4 * entry)
    return code, records, {i: ROM_BUS + at + 4 * entry | 1 for i, entry in SERVANTS.values() if entry is not None}


def ritual(rom, at):
    """The code for ROM offset `at`, its hooks and its effect-table entries."""
    code, records = (HERE / "systems/ritual.bin").read_bytes(), {}
    for hook, before, entry in RITUAL_SYSTEM:
        if rom[hook:hook + len(before)] != before:
            sys.exit(f"Ritual cards: the game's code is not as expected at {hook:#x}")
        records[hook] = jump(ROM_BUS + at + u32(code, 4 * entry))
    for literal, konami_id in RITUAL_OFF:
        assert u32(rom, literal) == konami_id
        records[literal] = struct.pack("<I", 0xFFFFFFFF)
    own = lambda r: ROM_BUS + at + u32(code, 4 * r) | 1 if 0 < r < 16 else r
    return code, records, {i: tuple(map(own, row)) for i, row in RITUAL.values()}


def convergence(rom, monsters, colours, at):
    """The code for ROM offset `at`, the records that make the game use it, and the effects' routines."""
    code, records, start = bytearray(), [], {}
    for name, hooks in (("convergence", SYSTEM), ("arrival", ARRIVAL_SYSTEM), ("frame", FRAME_SYSTEM)):
        start[name] = at + len(code)
        code += (HERE / "systems" / f"{name}.bin").read_bytes()
        code += b"\0" * (-len(code) % 4)
        for hook, before, entry in hooks:
            if rom[hook:hook + len(before)] != before:
                sys.exit(f"Convergence: the game's code is not as expected at {hook:#x}")
            to = ROM_BUS + start[name] + 4 * entry
            records.append((hook, jump(to) if len(before) == 8 else struct.pack("<I", to)))
    assert code.count(MONSTERS_AT) >= 3 and at % 4 == 0
    code = code.replace(MONSTERS_AT, struct.pack("<I", ROM_BUS + at + len(code)))
    for konami_id, card in monsters:
        materials = card["materials"]
        if not 2 <= len(materials) <= 3:
            sys.exit(f"materials {materials}: name the Attributes or Types of 2 or 3 monsters")
        text = materials_text(materials).encode("cp1252")
        assert len(text) < 88
        code += struct.pack("<HB3sBx88s", konami_id, len(materials), bytes(map(material, materials)),
                            ATTRIBUTES[card["attribute"]] if card.get("resonance") else 0, text)
    code += b"\0" * 4
    assert code.count(FRAME_AT) == 1
    code = code.replace(FRAME_AT, struct.pack("<I", ROM_BUS + at + len(code)))
    code += frame(rom, colours, at + len(code))
    for first, count in RECIPES:                                        # not by Polymerization
        for recipe in range(first, first + 8 * count, 8):
            if struct.unpack_from("<H", rom, recipe)[0] in [m[0] for m in monsters]:
                records.append((recipe, b"\0\0"))
    return bytes(code), records, {konami_id: ROM_BUS + start["arrival"] + 4 * ARRIVAL[card["effect"]] | 1
                                  for konami_id, card in monsters if card.get("effect") in ARRIVAL}


def championship_decks(rom, decks, konami_ids, at):
    """The lists for ROM offset `at`: 29 x {address or 0, count}, then the Konami IDs. `konami_ids` by card name."""
    table, lists = bytearray(8 * (OPPONENTS + 1)), bytearray()
    for deck in decks:
        number, name = deck["opponent"], f"championship.toml: deck of opponent {deck['opponent']}"
        if not 1 <= number <= OPPONENTS or table[8 * number]:
            sys.exit(f"{name}: no such opponent, or listed twice")
        for card in {**deck.get("cards", {}), **deck.get("add", {}), **deck.get("remove", {})}:
            if card not in konami_ids:
                sys.exit(f"{name}: there is no card '{card}'")
        if "cards" in deck:
            cards = []
        else:
            address, count = struct.unpack_from("<IH", rom, DECK_TABLE + 12 * number)
            cards = list(struct.unpack_from(f"<{count}H", rom, address - ROM_BUS))
        for card, count in deck.get("remove", {}).items():
            for _ in range(count):
                if konami_ids[card] not in cards:
                    sys.exit(f"{name}: does not hold {count} x '{card}'")
                cards.remove(konami_ids[card])
        for card, count in {**deck.get("cards", {}), **deck.get("add", {})}.items():
            cards += [konami_ids[card]] * count
        most = max(cards, key=cards.count)
        if not 1 <= len(cards) <= 60 or cards.count(most) > 3:
            sys.exit(f"{name}: {len(cards)} cards, up to {cards.count(most)} of one; allowed are 60 and 3")
        struct.pack_into("<II", table, 8 * number, ROM_BUS + at + len(table) + len(lists), len(cards))
        lists += struct.pack(f"<{len(cards)}H", *cards)
    for number in range(1, OPPONENTS + 1):                      # the others as in the game, whatever the campaign plays now
        if not table[8 * number + 4]:
            address, count = struct.unpack_from("<IH", rom, DECK_TABLE + 12 * number)
            struct.pack_into("<II", table, 8 * number, ROM_BUS + at + len(table) + len(lists), count)
            lists += rom[address - ROM_BUS:address - ROM_BUS + 2 * count]
    return bytes(table + lists)


def campaign_decks(rom, at, konami_ids):
    """The lists of campaign_decks.toml for ROM offset `at`, and the entries of the game's table that lead to them."""
    lists, records = bytearray(), {}
    for deck in tomllib.loads((HERE / "campaign_decks.toml").read_text("utf-8"))["deck"]:
        number, name = deck["opponent"], f"campaign_decks.toml: deck of opponent {deck['opponent']}"
        entry = DECK_TABLE + 12 * number
        if not 1 <= number <= OPPONENTS or entry in records:
            sys.exit(f"{name}: no such opponent, or listed twice")
        cards = deck_list(name, deck, konami_ids)
        records[entry] = struct.pack("<IH", ROM_BUS + at + len(lists), len(cards))      # the notes behind it stay
        lists += struct.pack(f"<{len(cards)}H", *cards)
    return bytes(lists), records


def deck_list(name, deck, konami_ids):
    """The Konami IDs of a deck, all named cards and nothing else."""
    cards = []
    for group in ("monsters", "spells", "traps", "fusion"):
        for card, count in deck.get(group, {}).items():
            if card not in konami_ids or not 1 <= count <= 3:
                sys.exit(f"{name}: {count} x '{card}': no such card, or not 1 to 3 of it")
            cards += [konami_ids[card]] * count
    main = len(cards) - sum(deck.get("fusion", {}).values())
    if not 40 <= main <= 60:
        sys.exit(f"{name}: {main} cards, allowed are 40 to 60")
    return cards


def custom(rom, championship_mode, konami_ids):
    code, hooks = (HERE / "custom/custom.bin").read_bytes(), {}
    assert code.count(CUSTOM_MODE) == 1 and code.count(STARTER_DECK) == 1
    code = code.replace(CUSTOM_MODE, struct.pack("<I", championship_mode))
    if (HERE / "starter_decks.toml").exists():
        decks = tomllib.loads((HERE / "starter_decks.toml").read_text("utf-8"))["deck"]
        numbers = {struct.unpack_from("<H", rom, 0x99A64 + 2 * n)[0]: n for n in range(1, 1139)}
        at = code.index(STARTER_DECK) + 4
        if len(decks) > 3 or any(code[at:at + 3 * 160]):
            sys.exit("starter_decks.toml: the game has room for three decks")
        for i, deck in enumerate(decks):
            cards = [numbers[c] for c in deck_list(f"starter_decks.toml: {deck['name']}", deck, konami_ids)]
            assert len(cards) <= 80
            here = at + 160 * i
            code = code[:here] + struct.pack(f"<{len(cards)}H", *cards) + code[here + 2 * len(cards):]
    for hook, before, entry in CUSTOM_SYSTEM:
        if rom[hook:hook + len(before)] != before:
            sys.exit(f"Customisation: the game's code is not as expected at {hook:#x}")
        hooks[hook] = jump(u32(code, 4 * entry))
    return code, hooks


def shadow(rom, konami_ids, convergence, others):
    """The Shadow Encounters' code, their data, and the hooks. `convergence`: names of all Convergence Monsters; `others`: the hooks so far."""
    sys.path[:0] = [str(HERE / "custom")]
    from fields import picture as field_picture, tinted
    code = (HERE / "shadow/shadow.bin").read_bytes()
    assert code.count(SHADOW_MARK) == 1 and len(code) <= SHADOW_DATA - SHADOW_AT
    entry, at = lambda i: u32(code, 4 * i), code.index(SHADOW_MARK) + 4
    following, hooks = bytearray(16), {}
    for hook, before, number, shared in SHADOW_SYSTEM:
        if rom[hook:hook + len(before)] != before:
            sys.exit(f"Shadow Encounters: the game is not as expected at {hook:#x}")
        if shared:                                              # the Championship was there first: on to it
            struct.pack_into("<I", following, 4 * shared - 4, u32(others[hook], 4))
        hooks[hook] = jump(entry(number) & ~1) if len(before) == 8 else struct.pack("<I", entry(number))
    struct.pack_into("<I", following, 12, u32((HERE / "custom/custom.bin").read_bytes(), 0) | 1)
    code = code[:at] + following + code[at + len(following):]

    settings = tomllib.loads((HERE / "shadow/shadow.toml").read_text("utf-8"))
    numbers = {struct.unpack_from("<H", rom, KONAMI_IDS + 2 * i)[0]: i + 1 for i in range(CARDS)}

    def number(name, card):
        if card not in konami_ids:
            sys.exit(f"shadow.toml: {name}: there is no card '{card}'")
        return numbers[konami_ids[card]]

    bosses, order = {b["id"]: b for b in settings["boss"]}, settings["order"]
    if len(bosses) != len(settings["boss"]) or not all(0 <= i < SHADOW_BOSSES for i in bosses) or sorted(order) != sorted(bosses):
        sys.exit(f"shadow.toml: every boss needs an `id` of their own from 0 to {SHADOW_BOSSES - 1} and stands once in `order`")
    if not (1 <= settings["wins"] <= 50 and 1 <= settings["losses_until_free"] <= 200 and 1 <= settings["convergence_chance"] <= 100):
        sys.exit("shadow.toml: `wins`, `losses_until_free` or `convergence_chance` is out of range")
    head, boss_size = 4 + 4 + SHADOW_BOSSES + 144, 4 + 4 * 6 + 4 * 5 + 8 * 4 + 8
    data = bytearray(head + SHADOW_BOSSES * boss_size)
    strengths = tomllib.loads((HERE / "championship.toml").read_text("utf-8"))["matches"]["strengths"]
    data += bytes([0, *strengths]).ljust(32, b"\0")             # for the Duelist Cup, shadow/cup.c
    bits = bytearray(144)
    for name in convergence:
        n = number("Convergence", name)
        bits[n >> 3] |= 1 << (n & 7)
    struct.pack_into(f"<4s4B{SHADOW_BOSSES}s144s", data, 0, b"SHDO", settings["wins"], settings["losses_until_free"],
                     settings["convergence_chance"], len(order), bytes(order), bytes(bits))

    def lay(more):
        here = len(data)
        data.extend(more + b"\0" * (-len(more) % 4))
        return ROM_BUS + SHADOW_DATA + here

    given = set()
    for i, boss in bosses.items():
        name = boss["name"]
        for key, most in SHADOW_TEXT.items():
            if len(boss[key]) > most:
                sys.exit(f"shadow.toml: {name}: `{key}` is longer than {most} characters")
        if len(boss["story"]) > 5 or any(len(line) > 26 for line in boss["story"]):
            sys.exit(f"shadow.toml: {name}: `story` may have 5 lines of 26 characters")
        field = number(name, boss["field_spell"])
        if u32(rom, STATS + 4 * (field - 1)) >> 20 & 31 != 22:
            sys.exit(f"shadow.toml: {name}: {boss['field_spell']} is not a Spell")
        text = lambda t: lay(t.encode("cp1252") + b"\0")
        lists = []
        cards = deck_list(f"shadow.toml: {name}", boss["deck"], konami_ids)
        if {c for group in boss["deck"].values() for c in group} & convergence:
            sys.exit(f"shadow.toml: {name}: the computer cannot Convergence Summon")
        lists += [lay(struct.pack(f"<{len(cards)}H", *cards)), len(cards)]
        for key, least, most in SHADOW_LISTS:
            named = boss[key]
            if not least <= len(set(named)) == len(named) <= most or (key == "theme") == bool(set(named) & convergence) and named:
                sys.exit(f"shadow.toml: {name}: `{key}` needs {least} to {most} different cards, and Convergence Monsters stand in the other two")
            lists += [lay(struct.pack(f"<{len(named)}H", *(number(name, c) for c in named))), len(named)]
        given |= set(boss["signature"]) | set(boss["convergence"])
        pixels = field_picture(HERE / f"shadow/fields/{boss['picture']}.png")
        story = [text(line) for line in (boss["story"] + [""] * 5)[:5]]
        struct.pack_into("<2BH6I5I8I2I", data, head + i * boss_size, boss["opponent"], 1, field,
                         *(text(boss[k]) for k in ("name", "call", "title", "place", "field_spell", "pack")), *story, *lists,
                         lay(struct.pack(f"<{len(pixels)}H", *pixels)), lay(struct.pack("<16H", *tinted(boss["mat"]))))
    if convergence - given:
        sys.exit(f"shadow.toml: no pack holds {', '.join(sorted(convergence - given))}")

    ids = {konami_ids[c] for c in convergence}                  # out of the game's own packs: the list closes up, its count goes down
    for pack in range(PACK_LISTS):
        groups = u32(rom, PACKS + 8 * pack) - ROM_BUS
        for group in range(groups, groups + 64, 8):
            first, count = u32(rom, group) - ROM_BUS, u32(rom, group + 4)
            if not count:
                continue
            old = struct.unpack_from(f"<{count}H", rom, first)
            new = [c for c in old if c not in ids]
            assert new
            if len(new) != count:
                hooks[first] = struct.pack(f"<{len(new)}H", *new)
                hooks[group + 4] = struct.pack("<I", len(new))
    return code.ljust(SHADOW_DATA - SHADOW_AT, b"\0") + data, hooks


def championship(rom, at, konami_ids):
    """The code for ROM offset `at` with its tables, and its hooks."""
    settings = tomllib.loads((HERE / "championship.toml").read_text("utf-8"))
    bands, places = settings["bands"], settings["draw"]["places"]
    if len(places) != PLACES:
        sys.exit(f"championship.toml: `places` must name {PLACES} bands")
    for name, (first, last) in bands.items():
        if not 1 <= first <= last <= OPPONENTS or last - first + 1 < PLACES:     # so the draw always ends
            sys.exit(f"championship.toml: band '{name}' must lie in 1-{OPPONENTS} and hold {PLACES} opponents or more")
    strengths = [settings["matches"]["draws"], *settings["matches"]["strengths"]]
    if len(strengths) != OPPONENTS + 1 or not 0 <= strengths[0] <= 100 or not all(1 <= s <= 100 for s in strengths[1:]):
        sys.exit(f"championship.toml: `draws` must be 0-100, `strengths` {OPPONENTS} numbers from 1 to 100")
    code = (HERE / "systems/championship.bin").read_bytes()
    code += b"\0" * (-len(code) % 4)
    draw = b"".join(struct.pack("BB", bands[n][0], bands[n][1] - bands[n][0] + 1) for n in places)
    tables = draw + bytes(strengths)
    tables += b"\0" * (-len(tables) % 4)
    decks = at + len(code) + len(tables)
    address = lambda entry: ROM_BUS + at + u32(code, 4 * entry) | 1
    for placeholder, value in ((CHAMPIONSHIP_DRAW, ROM_BUS + at + len(code)), (CHAMPIONSHIP_STRENGTHS, ROM_BUS + at + len(code) + len(draw)),
                               (CHAMPIONSHIP_MODE, address(2)), (CHAMPIONSHIP_LAUNCH, u32((HERE / "custom/custom.bin").read_bytes(), 4) | 1), (CHAMPIONSHIP_DECKS, ROM_BUS + decks)):
        assert placeholder in code and at % 4 == 0
        code = code.replace(placeholder, struct.pack("<I", value))
    records = {}
    for hook, before, entry in CHAMPIONSHIP_SYSTEM:
        if rom[hook:hook + len(before)] != before:
            sys.exit(f"Championship: the game is not as expected at {hook:#x}")
        records[hook] = jump(address(entry) & ~1) if len(before) == 8 else struct.pack("<I", address(entry))
    return code + tables + championship_decks(rom, settings["deck"], konami_ids, decks), records


def ai(rom, at, konami_ids, mode):
    """The code for ROM offset `at`, and its hooks. `mode`: address of the Championship's mode, | 1."""
    code = (HERE / "systems/ai.bin").read_bytes()
    assert code.count(AI_MODE) == 1 and at % 4 == 0
    code = code.replace(AI_MODE, struct.pack("<I", mode))
    records = {hook: jump(ROM_BUS + at + u32(code, 4 * entry)) for hook, _, entry in AI_SYSTEM}
    records |= {hook: struct.pack("<H", 0xE000 | (to - hook - 4) // 2) for hook, _, to in AI_SKIPS}
    for (first, count), nothing, name in AI_LEARNS:
        ids = struct.unpack_from(f"<{count}H", rom, first)
        assert ids.count(nothing) == 1 and nothing not in konami_ids.values() and konami_ids[name] not in ids
        records[first + 2 * ids.index(nothing)] = struct.pack("<H", konami_ids[name])
    for hook, before, _ in AI_SYSTEM + AI_SKIPS:
        if rom[hook:hook + len(before)] != before:
            sys.exit(f"AI: the game's code is not as expected at {hook:#x}")
    return code, records


def effect_table(rom, resolves):
    """The effect table with new entries, {Konami ID: routine}, still sorted."""
    table = {u32(rom, at): rom[at:at + RECORD] for at in range(TABLE, TABLE + RECORDS * RECORD, RECORD)}
    present = {struct.unpack_from("<H", rom, KONAMI_IDS + 2 * i)[0] for i in range(CARDS)}
    for konami_id, routine in resolves.items():
        if isinstance(routine, tuple):                                  # a whole entry, for a card that had one
            assert konami_id in table
            table[konami_id] = struct.pack("<6I", konami_id, *routine)
            continue
        if konami_id in table:                                          # an entry that does nothing
            assert struct.unpack("<6I", table[konami_id])[1:] == (NOTHING, 0, 0, 0, 0)
        else:
            del table[min(SPARE & table.keys() - present, key=lambda k: abs(k - konami_id))]
        table[konami_id] = struct.pack("<6I", konami_id, routine, 0, 0, 0, 0)
    assert len(table) == RECORDS
    return b"".join(table[k] for k in sorted(table))


def balance(rom, index, written, free):
    """The records for balance.toml; adds texts to `free`. `written`: stats of our own cards by index."""
    settings = tomllib.loads((HERE / "balance.toml").read_text("utf-8"))
    words, records = dict(written), []
    for level in range(1, 8):
        for name, (atk, defence) in settings[f"level{level}"].items():
            i = index[name]
            old = u32(rom, STATS + 4 * i)
            if i in written or old >> 25 & 15 != level or atk % 10 or defence % 10 or not 0 <= max(atk, defence) <= 5110:
                sys.exit(f"balance.toml: {name} is one of our cards, not Level {level}, or has impossible numbers")
            words[i] = old >> 18 << 18 | atk // 10 << 9 | defence // 10
            records.append((STATS + 4 * i, struct.pack("<I", words[i])))
    for at, names in SEARCH_LIMITS:
        limits = {settings["search"][n] for n in names}
        if len(limits) != 1 or u32(rom, at) != 750:
            sys.exit(f"balance.toml: {names} share one limit")
        limit = limits.pop()
        records.append((at, struct.pack("<I", limit // 2)))
        for i in (index[n] for n in names):
            for language in range(LANGUAGES):
                entry = TEXT_TABLE + 4 * (LANGUAGES * i + language)
                start = TEXT_BASE + u32(rom, entry)
                text = rom[start:rom.index(0, start)]
                old, new = "1500", str(limit)
                digits = lambda t: b"".join(bytes([0x82, 0x4F + int(c)]) for c in t)        # Japanese
                for a, b in ((old.encode(), new.encode()), (b"1 500", f"{new[0]} {new[1:]}".encode()),
                             (digits(old), digits(new))):
                    if text.count(a) == 1:
                        break
                else:
                    sys.exit(f"balance.toml: no limit found in the text of {card_name(rom, i)}")
                records.append((entry, struct.pack("<I", FREE + len(free) - TEXT_BASE)))
                free += text.replace(a, b) + b"\0"
    free += b"\0" * (-len(free) % 4)
    number = {struct.unpack_from("<H", rom, KONAMI_IDS + 2 * i)[0]: i for i in range(CARDS)}
    for at in SHARED_LISTS:
        first, count = u32(rom, at) - ROM_BUS, struct.unpack_from("<H", rom, at + 4)[0]
        ids = struct.unpack_from(f"<{count}H", rom, first)
        atk = lambda k: words.get(number[k], u32(rom, STATS + 4 * number[k])) >> 9 & 511
        records.append((first, struct.pack(f"<{count}H", *sorted(ids, key=atk, reverse=True))))
    return records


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
    index, twice = {}, {}
    for i in range(CARDS):
        if index.setdefault(card_name(rom, i), i) != i:
            twice[card_name(rom, i)] = i

    monsters = []                                                   # Convergence Monsters
    records, free, used, resolves = [], bytearray(), set(), {}      # free = new data for the empty end of the ROM
    settings = tomllib.loads((HERE / "cards.toml").read_text("utf-8"))
    has_servants = has_ritual = False
    for card in settings["card"]:
        i = index.get(card["replaces"])
        if i is None or i in used:
            sys.exit(f"{card['name']}: '{card['replaces']}' is not a card, or is already replaced")
        used.add(i)
        if card.get("effect") in RITUAL:                            # a Spell or Trap keeps what kind it is
            if struct.unpack_from("<H", rom, KONAMI_IDS + 2 * i)[0] != RITUAL[card["effect"]][0]:
                sys.exit(f"{card['name']}: systems/ritual.s expects another card for {card['effect']}")
        elif card.get("effect") == "toon_kingdom":
            if struct.unpack_from("<H", rom, KONAMI_IDS + 2 * i)[0] != TOON_KINGDOM["konami_id"] or u32(rom, TOON_KINGDOM["off"]) != TOON_KINGDOM["konami_id"]:
                sys.exit(f"{card['name']}: bosses/bosses.c expects another card")
        elif u32(rom, STATS + 4 * i) >> 18 & 3 != (2 if "materials" in card else 0) or u32(rom, STATS + 4 * i) >> 29 == 0:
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
        elif card.get("effect") in SERVANTS:
            if SERVANTS[card["effect"]][0] != konami_id:
                sys.exit(f"{card['name']}: systems/servants.s expects another card for {card['effect']}")
            has_servants = True
        elif card.get("effect") in RITUAL:
            has_ritual = True
        elif card.get("effect") == "toon_kingdom":
            resolves[konami_id] = TOON_KINGDOM["entry"]
            records.append((TOON_KINGDOM["off"], struct.pack("<I", 0xFFFFFFFF)))
        elif "effect" in card:
            code, hook, resolve = effect(rom, card, konami_id, FREE + len(free))
            if resolve:
                resolves[konami_id] = resolve
            free += code + b"\0" * (-len(code) % 4)
            records.append(hook)
        if card.get("effect") not in RITUAL:
            records.append((STATS + 4 * i, struct.pack("<I", TOON_KINGDOM["stats"]) if card.get("effect") == "toon_kingdom" else stats(card)))
        palette, pixels = picture(HERE / "art" / card["art"])
        records += [(PALETTES + 128 * i, palette), (PICTURES + PICTURE_SIZE * i, pixels)]
        print(f"No. {i + 1:4} {card['replaces']} -> {card['name']}")
    records += balance(rom, index, {(at - STATS) // 4: struct.unpack("<I", data)[0] for at, data in records
                                    if STATS <= at < STATS + 4 * CARDS}, free)
    if monsters:
        code, hooks, routines = convergence(rom, monsters, settings["convergence_frame"], FREE + len(free))
        free += code
        records += hooks
        resolves |= routines
        free += b"\0" * (-len(free) % 4)
    if has_servants:                                            # needs the other cards' hooks: comes last
        code, hooks, routines = servants(rom, FREE + len(free), dict(records))
        free += code
        records = [r for r in records if r[0] not in hooks] + list(hooks.items())
        resolves |= routines
    type_bosses = [m for m in monsters if m[1].get("effect") == "type_boss"]
    boss_code = b""
    if type_bosses:                                             # in front of all the others
        boss_code, hooks, routines = bosses(rom, type_bosses, dict(records))
        records = [r for r in records if r[0] not in hooks] + list(hooks.items())
        resolves |= routines
    free += b"\0" * (-len(free) % 4)
    ids = {name: struct.unpack_from("<H", rom, KONAMI_IDS + 2 * i)[0] for name, i in index.items()}
    replaced = {card["replaces"]: ids[card["replaces"]] for card in settings["card"]}
    ids = {k: v for k, v in ids.items() if k not in replaced} | {c["name"]: replaced[c["replaces"]] for c in settings["card"]}
    at = FREE + len(free)
    code, hooks = championship(rom, at, ids)
    mode = ROM_BUS + at + u32(code, 4 * 2) | 1
    free += code + b"\0" * (-len(code) % 4)
    code, more = ai(rom, FREE + len(free), ids, mode)          # last, so nothing before it moves
    free += code
    hooks |= more
    free += b"\0" * (-len(free) % 4)
    second = {f"{name} 2": struct.unpack_from("<H", rom, KONAMI_IDS + 2 * i)[0] for name, i in twice.items()}
    if has_ritual:
        code, more, routines = ritual(rom, FREE + len(free))
        free += code + b"\0" * (-len(code) % 4)
        hooks |= more
        resolves |= routines
    lists, more = campaign_decks(rom, FREE + len(free), ids | second)
    free += lists
    hooks |= more
    look, more = custom(rom, mode, ids)
    hooks |= more
    encounters, more = shadow(rom, ids, {card["name"] for _, card in monsters}, hooks)
    hooks |= more
    assert not hooks.keys() & {at for at, _ in records}
    records += list(hooks.items())
    assert FREE + len(free) <= FREE_END and not any(rom[FREE:FREE + len(free)])
    assert FREE + len(free) <= CUSTOM_AT and CUSTOM_AT + len(look) <= FREE_END and not any(rom[CUSTOM_AT:CUSTOM_AT + len(look)])
    records += [(FREE, bytes(free)), (CUSTOM_AT, look)]
    if boss_code:
        assert CUSTOM_AT + len(look) <= BOSSES_AT and not any(rom[BOSSES_AT:BOSSES_AT + len(boss_code)])
        records.append((BOSSES_AT, boss_code))
    assert not any(rom[SHADOW_AT:SHADOW_AT + len(encounters)]) and BOSSES_AT + len(boss_code) <= SHADOW_AT
    records.append((SHADOW_AT, encounters))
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
